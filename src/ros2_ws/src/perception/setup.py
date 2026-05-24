from setuptools import setup

package_name = 'aqua_perception'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    package_dir={'': 'src'},
    install_requires=['setuptools', 'numpy'],
    zip_safe=True,
    maintainer='AQUA-X1 Team',
    maintainer_email='aqua@example.com',
    description='Perception layer for AQUA-X1',
    license='MIT',
    data_files=[
        ('share/' + package_name, ['package.xml']),
    ],
)
