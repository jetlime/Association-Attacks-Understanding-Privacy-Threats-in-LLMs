# Association Attacks: Understanding Privacy Threats in Large Language Models

Authors: Paul R. B. Houssel, Manjiang Yu and Priyanka Singha

This repository provides the code and experimental protocols for our study on association attacks and privacy threats in large language models (LLMs). It includes the implementation of attack methods, dataset generation, and analysis of results, as well as the code used to create tables and figures contained in our publication.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Repository Structure

- `./data/`: Contains the ground truth dataset, mapping entities to their respective Personally Identifiable Information (PII).
- `./dataset-creation/`: Contains the source code used to generate the ground truth PII dataset. This includes data pre-processing scripts and methods for synthesizing datasets.
- `./experiments/`: Implementation of the association attack methodology. This directory also includes scripts for analyzing the results of the experiments, including metrics calculation and evaluation procedures.
- `./results/`: Saved outputs from the models, stored as `.pkl` files, as well as the generated plots and tables for performance comparison and visual analysis.
- `./maildir/`: Contains the raw ENRON email dataset, which was used as a basis for experimentation and validation in this study.
