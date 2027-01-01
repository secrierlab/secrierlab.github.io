---
layout: post
title: "Reading homologous recombination deficiency from exomes and from single cells"
date: 2023-11-02
---
Tumours with homologous recombination deficiency (HRD) are sensitive to PARP inhibitors, which makes finding them clinically useful. HRD is usually called from mutational signatures, but these are hard to infer reliably from exome sequencing, and they record what has already happened rather than the tumour's current state.

We took two approaches at once. The first is a likelihood-based classifier that makes use of small insertions and deletions: including indel events, even at low levels, improves HRD classification in exome-sequenced breast cancers. The second is a 228-gene transcriptional signature, built with multinomial elastic net regression, that characterises HRD and BRCA1/2-defect status together and is associated with PARP inhibitor response.

Because the signature is transcriptional, it can be applied to single cells. Doing so suggests that HRD cancer cells interact with their microenvironment differently from proficient ones, with a decreased response to TNFα signalling.

[Read the paper in Genome Medicine](https://doi.org/10.1186/s13073-023-01239-7)
