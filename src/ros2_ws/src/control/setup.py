from setuptools import setup

package_name = 'aqua_control'

setup(
    name=package_name,
    version='1.0.0',
    packages=['control'],
    package_dir={'': 'src'},
    install_requires=['setuptools', 'numpy'],
    zip_safe=True,
    maintainer='AQUA-X1 Team',
    maintainer_email='aqua@example.com',
    description='Control layer for AQUA-X1 autonomous vessel',
    license='MIT',
    data_files=[
        ('share/' + package_name, ['package.xml']),
    ],
)
