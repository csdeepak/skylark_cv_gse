#!/bin/bash
# Second GPU session: two-photo models and a DINOv3 backbone. Logs in outputs/*.log.
cd ~/sky; export PYTHONUNBUFFERED=1; mkdir -p outputs/cache
go() { .venv/bin/python src/train_pair.py --predict "$@" > outputs/$2.log 2>&1 || echo "FAILED $2" >> outputs/failed.txt; }
D=convnext_small.dinov3_lvd1689m
.venv/bin/python -c "import timm; [timm.create_model(n, pretrained=True) for n in ('convnext_small.in12k_ft_in1k', '$D')]"
.venv/bin/python -c "
import sys; sys.path.insert(0, 'src')
from common import *
pixels(load_dev(), 'development', 'dev', 96, 768); pixels(load_eval(), 'evaluation-inputs', 'evalall', 96, 768)"
go --tag pair_small & go --tag pair_small_s1 --seed 100 & go --tag pair_dino --model $D & go --tag single_dino --single --model $D & wait
touch outputs/PAIR_DONE
