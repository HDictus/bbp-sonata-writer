import imp
from setuptools import setup, find_packages


VERSION = '0.0.1'

with open('README.md', encoding='utf-8') as f:
    README = f.read()

setup(
    name='bbp-sonata-writer',
    author="Hugo Dictus",
    version=VERSION,
    long_description=README,
    long_description_content_type="text/md",
    description="Writing bluepysnap-compatible sonata files from dataframes",
    license="MIT",
    python_requires='>=3.8',
    packages=find_packages(),
    install_requires=[
        'pandas',
        'bluepysnap',
        'pytest'
    ],

    classifiers=[
        'Development Status :: Beta'
    ],
)
