"""
Setuptools setup script for backward compatibility
"""

from setuptools import setup, find_packages

setup(
    packages=find_packages(),
    entry_points={
        'console_scripts': [
            'node-cleanup=node_cleanup.cli:main',
            'node-cleanup-gui=node_cleanup.app:main',
        ],
    },
)