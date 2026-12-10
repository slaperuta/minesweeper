Remove-Item "multitest/out" -Recurse -Force
New-Item -Path "multitest/out" -ItemType Directory -Force

python ./src/circuit.py multitest/in/and.txt multitest/out/and_circuit >> multitest/out/and.out
python ./src/circuit.py multitest/in/junction.txt multitest/out/junction_circuit >> multitest/out/junction.out
python ./src/circuit.py multitest/in/or.txt multitest/out/or_circuit >> multitest/out/or.out
python ./src/circuit.py multitest/in/src.txt multitest/out/src_circuit >> multitest/out/src.out
python ./src/circuit.py multitest/in/xor.txt multitest/out/xor_circuit >> multitest/out/xor.out
python ./src/circuit.py multitest/in/no_not.txt multitest/out/src_circuit >> multitest/out/no_not.out
python ./src/circuit.py multitest/in/no_xor.txt multitest/out/xor_circuit >> multitest/out/no_xor.out