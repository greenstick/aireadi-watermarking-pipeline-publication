# AI-READI Watermark Pipeline

## Description

The repository contains a Python pipeline for applying watermark to the AI-READI dataset based on the file type. It depends on the AI-READI watermark-library.

<div align="center">

<img src="https://freesvg.org/img/1653682897science-svgrepo-com.png" alt="logo" width="200" height="auto" />

<br />

<h1>AI-READI Watermarking Pipeline [Publication Version]</h1>

<p>
A publication copy of the AI-READI Watermarking Pipeline.
</p>

<br />

<p>
  <a href="https://github.com/AI-READI/aireadi-watermarking-pipeline-publication/graphs/contributors">
    <img src="https://img.shields.io/github/contributors/AI-READI/template.svg?style=flat-square" alt="contributors" />
  </a>
  <a href="https://github.com/AI-READI/aireadi-watermarking-pipeline-publication/stargazers">
    <img src="https://img.shields.io/github/stars/AI-READI/template.svg?style=flat-square" alt="stars" />
  </a>
  <a href="https://github.com/AI-READI/aireadi-watermarking-pipeline-publication/issues/">
    <img src="https://img.shields.io/github/issues/AI-READI/template.svg?style=flat-square" alt="open issues" />
  </a>
  <a href="https://github.com/AI-READI/aireadi-watermarking-pipeline-publication/blob/main/LICENSE">
    <img src="https://img.shields.io/github/license/AI-READI/template.svg?style=flat-square" alt="license" />
  </a>
<!--   <a href="https://doi.org/10.5281/zenodo.6407300">
    <img src="https://zenodo.org/badge/DOI/10.5281/zenodo.6407300.svg" alt="doi" />
  </a> -->
</p>

</div>

<br />

## Getting started

### Requirements

- Python >= 3.13
- [Azure Command Line Interface](https://learn.microsoft.com/en-us/cli/azure/)
- [AzCopy](https://learn.microsoft.com/en-us/azure/storage/common/storage-use-azcopy-v10) >= `V10`
- Login to the appropriate Azure tenent

### Setup & Execution

1. Copy the env.sample to .env
2. Update the .env with the appropriate values
3. Add the watermarking library configuration: `ai-readi_watermarking-lib_config.json`
4. Initialize the virtualenv module

   ```sh
   python -m venv .venv
   /bin/bash .venv/bin/activate
   ```

5. Install the dependencies

   ```sh
   python -m pip install -e .
   ```

6. Run the `batch.py` script

   ```sh
   python batch.py
   ```

## Issues and Feedback

To report any issues with the software, suggest improvements, or request a new feature, please open a new issue via the [Issues](https://github.com/AI-READI/template/issues) tab. Provide adequate information (operating system, steps leading to error, screenshots) so we can help you efficiently.

## License

This work is licensed under
[MIT](https://opensource.org/licenses/mit). See [LICENSE](https://github.com/AI-READI/template/blob/main/LICENSE) for more information.

<a href="https://aireadi.org" >
  <img src="https://www.channelfutures.com/files/2017/04/3_0.png" height="30" />
</a>
