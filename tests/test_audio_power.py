"""Exercise PCM playback and disk sync on disposable QEMU guests."""
import array
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'tools')]
import populate
from qemu_drive import Monitor, SerialConsole


def clip(level):
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as out:
        out.setparams((2, 2, 44100, 0, 'NONE', 'NONE'))
        out.writeframes((level.to_bytes(2, 'little', signed=True)*64 +
                         (-level).to_bytes(2, 'little', signed=True)*64)*128)
    return buf.getvalue()


def run(image, card, backend, tmp):
    disk = tmp / 'disk.img'
    with disk.open('wb') as out, image.open('rb') as src:
        out.write(src.read(populate.HBFS_SUPERBLOCK_LBA * 512))
        out.truncate(32 << 20)
    fs = populate.FSImage(str(disk), version=4)
    for name in ('mix', 'fi_io'):
        fs.add_file(name, (ROOT / 'programs' / (name + '.bin')).read_bytes())
    fs.add_file('a.wav', clip(512))
    fs.add_file('b.wav', clip(1024))
    fs.finalize()
    args = ['qemu-system-i386', '-cpu', 'qemu32,family=15,model=2,stepping=7',
            '-m', '512', '-nic', 'none', '-audiodev', backend+',id=snd0',
            '-device', card+',audiodev=snd0', '-drive', 'file=disk.img,format=raw,if=ide',
            '-display', 'none', '-monitor', 'unix:m,server=on,wait=off',
            '-serial', 'unix:s,server=on,wait=on', '-no-reboot']
    proc = subprocess.Popen(args, cwd=tmp)
    try:
        ser = SerialConsole(str(tmp/'s'))
        mon = Monitor(str(tmp/'m'))
        assert ser.wait_for('SHELL_READY', 60, proc), ser.text()[-500:]
        hardware = next(x for x in ser.text().splitlines() if 'HW_BOOT' in x)
        print(hardware)
        assert ('sb16=1 ac97=0' if card == 'sb16' else 'sb16=0 ac97=1') in hardware

        def command(line):
            mark = len(ser.text())
            ser.send_line(line)
            time.sleep(1.5)
            result = ser.text()[mark:] + mon.screen()
            print(line, result.strip()[-300:])
            return result
        status = command('repair status')
        mon.cmd('wavcapture out.wav snd0 44100 16 2')
        playback = command('mix a.wav b.wav')
        mon.cmd('stopcapture 0')
        with wave.open(str(tmp/'out.wav')) as audio:
            pcm = array.array('h', audio.readframes(audio.getnframes()))
        print('peak', max(pcm, default=0), min(pcm, default=0))
        if card == 'sb16':
            command('fi_io')
            result = command('shutdown')
            assert 'SYNC_FAILED' in result
            assert 'SYNC_FAILED' in command('reboot') and proc.poll() is None
        else:
            ser.send_line('shutdown')
            assert proc.wait(timeout=15) == 0
        assert 'HBFS_MOUNTED' in status
        assert 'Mix complete' in playback and pcm.count(1536) > 100 and pcm.count(-1536) > 100
        print('PASS', card, backend)
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=10)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='/tmp') as folder:
        run(Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(folder))
