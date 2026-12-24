#!/bin/bash
# After gpu_run.sh prints SETUP_OK. Four planned setups in parallel, then two bigger models. Logs in outputs/*.log.
cd ~/sky; export PYTHONUNBUFFERED=1; N=$(( $(nproc)/4 )); [ $N -gt 6 ] && N=6
go() { .venv/bin/python src/train.py --predict --threads $N "$@" > outputs/$2.log 2>&1 || echo "FAILED $2" >> outputs/failed.txt; }
.venv/bin/python -c "
import timm
for n in ('convnext_nano.in12k_ft_in1k','convnext_small.in12k_ft_in1k'): timm.create_model(n, pretrained=True)"
go --tag nano_none --mask none & go --tag nano_dim --mask dim &
go --tag nano_none_hi --mask none --h 96 --w 768 & go --tag nano_dim_hi --mask dim --h 96 --w 768 & wait
touch outputs/ROUND1_DONE
go --tag small_none_hi --mask none --h 96 --w 768 --model convnext_small.in12k_ft_in1k --lr 1e-4 &
go --tag small_dim_hi --mask dim --h 96 --w 768 --model convnext_small.in12k_ft_in1k --lr 1e-4 & wait
touch outputs/ROUND2_DONE
