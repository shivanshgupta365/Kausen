"""Run the pinned local MLX trainer with explicit device memory limits."""
import os
os.environ['HF_HUB_OFFLINE'] = '1'
os.environ['HF_HUB_DISABLE_TELEMETRY'] = '1'
os.environ['DO_NOT_TRACK'] = '1'
import mlx.core as mx
mx.set_memory_limit(3 * 1024 ** 3)
mx.set_cache_limit(256 * 1024 ** 2)
mx.set_wired_limit(2 * 1024 ** 3)
from mlx_lm.lora import main
if __name__ == '__main__':
    main()
