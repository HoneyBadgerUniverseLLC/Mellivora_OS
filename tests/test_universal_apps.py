#!/usr/bin/env python3
"""Host qualification for the native universal application cores."""
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    (["T:HELLO", "E:"], [], ["HELLO"]),
    (["C:A=99+2", "T:#A", "C:A=3-9", "T:#A", "C:A=12*12",
      "T:#A", "C:A=25/4", "T:#A", "E:"], [], ["01", "94", "44", "06"]),
    (["Z:A", "B:A", "B:A", "T:#A", "E:"], [], ["02"]),
    (["C:A=5", "X:A>4", "Y:T:YES", "N:T:NO", "E:"], [], ["YES"]),
    (["A:", "M:YES,Y", "Y:T:OK", "N:T:NO", "E:"], ["YES"], ["OK"]),
    (["A:", "M:YES,Y", "Y:T:OK", "N:T:NO", "E:"], ["yes"], ["NO"]),
    (["J:A", "T:SKIP", "%A:T:OK", "E:"], [], ["OK"]),
    (["U:A", "T:BACK", "E:", "%A:T:SUB", "R:"], [], ["SUB", "BACK"]),
    (["A:#A", "T:#A", "E:"], ["24"], ["24"]),
    (["C:A=1/0", "E:"], [], ["DIVISION BY ZERO"]),
    (["R:"], [], ["[PILOT ERROR]"]),
    (["A:$A", "A:$Z", "T:$A/$Z", "E:"], ["HELLO", "WORLD"], ["HELLO/WORLD"]),
    (["A:$A", "T:$A", "E:"], ["12345678901234567890"], ["12345678901234"]),
    (["A:$A", "A:#A", "T:$A/#A", "E:"], ["HELLO", "24"], ["HELLO/24"]),
    (["Q:99", "T:#Z", "Q:99", "T:#Z", "Q:01", "T:#Z", "E:"], [], ["64", "75", "00"]),
    (["A:", "A:#A", "M:YES", "Y:T:OK", "N:T:NO", "E:"], ["YES", "24"], ["OK"]),
    (["Q:00", "E:"], [], ["[PILOT ERROR]"]),
]

def main():
    with tempfile.TemporaryDirectory() as tmp:
        for name in ("pilot", "tessera"):
            exe = Path(tmp) / name
            subprocess.run([os.environ.get("CC", "cc"), "-std=c11", "-Wall", "-Wextra",
                            "-Werror", "-D"+name.upper()+"_HOST",
                            str(ROOT/"c/prog"/(name+".c")), "-o", str(exe)], check=True)
            if name == "tessera":
                assert subprocess.check_output([str(exe)], timeout=5).strip() == b"TESSERA_OK"
                out=subprocess.check_output([str(exe),"--interactive"],input=b"tfq",timeout=5).decode()
                assert "Repeat period 4 shift (1,1)" in out and "Generation 4  Population 5" in out
                test=Path(tmp)/"tessera-reference"
                subprocess.run([os.environ.get("CC","cc"),"-std=c11","-Wall","-Wextra","-Werror",str(ROOT/"tests/tessera_reference.c"),"-o",str(test)],check=True)
                subprocess.run([str(test)],check=True,timeout=5)
                print("PASS TesseraGrid engine, bounded find-repeat and full-cell conformance")
                continue
            for lines, answers, expected in CASES:
                source = "\n".join(lines + ["/RUN"] + answers + ["/QUIT", ""])
                output = subprocess.check_output([str(exe)], input=source.encode(), timeout=5).decode()
                actual = output.rsplit("PILOT> ", 2)[-2].replace("? ", "")
                assert [s for s in actual.splitlines() if s and s != "[END]"] == expected, (lines, output)
            print(f"PASS HB PILOT {len(CASES)} portable cases")
if __name__ == "__main__":
    main()
