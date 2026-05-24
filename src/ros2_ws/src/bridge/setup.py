from setuptools import setup

package_name = 'aqua_bridge'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    package_dir={'': 'src'},
    install_requires=['setuptools', 'paho-mqtt>=2.0.0'],
    zip_safe=True,
    maintainer='AQUA-X1 Team',
    maintainer_email='aqua@example.com',
    description='Hardware bridge and mission control for AQUA-X1',
    entry_points={
        'console_scripts': [
            'motor_bridge = bridge.motor_bridge:main',
            'mission_control = bridge.mission_control:main',
            'comm_node = bridge.comm_node:main',
        ],
    },
    license='MIT',
    data_files=[
        ('share/' + package_name, ['package.xml']),
    ],
)
