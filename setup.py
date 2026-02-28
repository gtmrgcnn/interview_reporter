"""Setup configuration for Interview Reporter."""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_path = Path(__file__).parent / 'README.md'
long_description = ""
if readme_path.exists():
    long_description = readme_path.read_text(encoding='utf-8')

# Read requirements
requirements_path = Path(__file__).parent / 'requirements.txt'
requirements = []
if requirements_path.exists():
    requirements = [line.strip() for line in requirements_path.read_text().split('\n')
                   if line.strip() and not line.startswith('#')]

setup(
    name='interview-reporter',
    version='1.0.0',
    description='Automated Interview Report Generation System with AI-powered analysis',
    long_description=long_description,
    long_description_content_type='text/markdown',
    author='Interview Reporter Team',
    author_email='',
    url='https://github.com/yourusername/interview-reporter',
    license='MIT',
    
    # Use src layout
    package_dir={'': 'src'},
    packages=find_packages(where='src'),
    
    python_requires='>=3.8',
    install_requires=requirements,
    
    entry_points={
        'console_scripts': [
            'interview-reporter=interview_reporter.cli:cli',
        ],
    },
    
    extras_require={
        'dev': [
            'pytest>=6.0',
            'pytest-cov',
            'black',
            'flake8',
        ],
        'pdf': [
            'pdfminer.six>=20221105',
        ],
        'docx': [
            'python-docx>=0.8.10',
        ],
    },
    
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Intended Audience :: Information Technology',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Topic :: Multimedia :: Sound/Audio',
        'Topic :: Office/Business',
        'Topic :: Text Processing',
    ],
    
    keywords=[
        'interview',
        'report',
        'generation',
        'ai',
        'llm',
        'ollama',
        'whisper',
        'automation',
        'candidate',
        'evaluation',
    ],
    
    project_urls={
        'Documentation': 'https://github.com/yourusername/interview-reporter#readme',
        'Source': 'https://github.com/yourusername/interview-reporter',
        'Tracker': 'https://github.com/yourusername/interview-reporter/issues',
    },
)
