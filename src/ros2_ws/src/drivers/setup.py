from setuptools import setup

package_name = 'aqua_drivers'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    package_dir={'': 'src'},
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='AQUA-X1 Team',
    maintainer_email='aqua@example.com',
    description='Hardware drivers for AQUA-X1 sensors',
    license='MIT',
    data_files=[
        ('share/' + package_name, ['package.xml']),
    ],
)
