"""Budgeted single-speaker Piper training, adapted from the recorded pilot run.

Run inside the pinned Piper training environment described in docs/VOICE_WORKFLOW.md.
VOICE_TRAINING_DIR selects evidence/checkpoint output; VOICE_TRAIN_BUDGET_SECONDS
sets the trainer timer. The caller must also provide an outer process/job deadline.
"""
import json
import logging
import os
from pathlib import Path
import time

import torch
from lightning.pytorch.callbacks import Callback, ModelCheckpoint, Timer
from piper_tts.train.__main__ import VitsLightningCLI
from piper_tts.train.checkpoint import allow_checkpoint_paths
from piper_tts.train.vits.dataset import VitsDataModule
from piper_tts.train.vits.lightning import VitsModel

ROOT = Path(os.environ.get('VOICE_TRAINING_DIR', 'training')).resolve()
BUDGET = int(os.environ.get('VOICE_TRAIN_BUDGET_SECONDS', '3500'))
if BUDGET <= 0:
    raise ValueError('VOICE_TRAIN_BUDGET_SECONDS must be positive')


class Evidence(Callback):
    def on_train_start(self, trainer, model):
        self.started = time.monotonic()
        (ROOT / 'training-start.json').write_text(json.dumps({
            'unix': time.time(), 'budget_seconds': BUDGET,
            'gpu': torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
        }, indent=2))

    def on_train_epoch_end(self, trainer, model):
        row = {'epoch': trainer.current_epoch, 'global_step': trainer.global_step,
               'elapsed_seconds': round(time.monotonic() - self.started, 2),
               'metrics': {k: float(v) for k, v in trainer.callback_metrics.items()
                           if hasattr(v, 'numel') and v.numel() == 1}}
        with (ROOT / 'progress.jsonl').open('a') as out:
            out.write(json.dumps(row) + '\n')

    def on_fit_end(self, trainer, model):
        trainer.save_checkpoint(ROOT / 'final.ckpt')
        (ROOT / 'training-complete.json').write_text(json.dumps({
            'epochs_completed': trainer.current_epoch,
            'global_step': trainer.global_step,
            'elapsed_seconds': round(time.monotonic() - self.started, 2),
        }, indent=2))


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    if (ROOT / 'training-start.json').exists():
        raise RuntimeError('Use a new output directory; an earlier run must not be overwritten')
    allow_checkpoint_paths()
    logging.basicConfig(level=logging.INFO)
    torch.set_num_threads(min(4, os.cpu_count() or 1))
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    VitsLightningCLI(VitsModel, VitsDataModule, trainer_defaults={
        'callbacks': [Evidence(), Timer(duration={'seconds': BUDGET}, interval='step'),
                      ModelCheckpoint(dirpath=str(ROOT / 'checkpoints'), filename='last',
                                      save_top_k=1, every_n_epochs=25,
                                      enable_version_counter=False)],
    })


if __name__ == '__main__':
    main()
