"""parametersnitt av iterater (Polyak): python middel.py ut fil.."""
import sys,numpy as np
np.save(sys.argv[1],np.mean([np.load(f) for f in sys.argv[2:]],0))
