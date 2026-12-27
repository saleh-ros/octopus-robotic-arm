import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'octopus_arm_description'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
        (os.path.join('share', package_name, 'urdf'), glob('urdf/*.urdf')),
        (os.path.join('share', package_name, 'rviz'), glob('rviz/*.rviz')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Saleh Houranfar',
    maintainer_email='saleh-ros@users.noreply.github.com',
    description='URDF and 8-servo tendon kinematics for 15-segment octopus robotic arm',
    license='MIT',
    entry_points={
        'console_scripts': [
            'tendon_kinematics = octopus_arm_description.tendon_kinematics:main',
        ],
    },
)
