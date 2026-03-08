# Contributing to LinkedIn Career Agent

We love your input! We want to make contributing to this project as easy and transparent as possible.

## Development Process

1. Fork the repo and create your branch from `main`.
2. If you've added code that should be tested, add tests.
3. If you've changed APIs, update the documentation.
4. Ensure the test suite passes.
5. Make sure your code lints.
6. Issue that pull request!

## Local Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/linkedin-career-agent.git
cd linkedin-career-agent

# Set up backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements-dev.txt
pre-commit install

# Set up frontend
cd ../frontend
npm install