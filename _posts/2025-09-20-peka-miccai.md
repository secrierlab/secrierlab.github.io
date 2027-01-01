---
layout: post
title: "PEKA presented at MICCAI 2025"
date: 2025-09-20
---
Image foundation models have done well on many pathology tasks, but predicting gene expression from a slide is still hard: the image model and the transcriptomic model see the world differently, and aligning them is expensive.

**PEKA** (Parameter Efficient Knowledge trAnsfer) closes that gap cheaply. It uses Block-Affine Adaptation together with knowledge distillation and structure alignment losses, so that a pathology model learns from a single-cell foundation model during training and then predicts expression from the image alone.

We evaluated it on spatial transcriptomics datasets covering several tissue types, 206,123 image tiles with matched expression profiles in all. PEKA improved on the baseline foundation models by at least 5%, and outperformed other parameter-efficient fine-tuning strategies. The work was presented at MICCAI 2025 in Daejeon.

[Read the paper](https://doi.org/10.1007/978-3-032-04981-0_57) · [Code on GitHub](https://github.com/RunningStone/PEKA)
