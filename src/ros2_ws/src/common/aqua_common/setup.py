from setuptools import setup

package_name = 'aqua_common'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    install_requires=['setuptools', 'numpy'],
    zip_safe=True,
    maintainer='AQUA-X1 Team',
    description='Shared utilities for AQUA-X1 autonomous vessel',
)
