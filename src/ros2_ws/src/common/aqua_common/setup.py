from setuptools import setup

package_name = 'aqua_common'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='AQUA-X1 Team',
    maintainer_email='aqua@example.com',
    description='Shared utilities for AQUA-X1 autonomous vessel',
    license='MIT',
    data_files=[
        ('share/' + package_name, ['package.xml']),
    ],
)
