from setuptools import find_packages, setup

package_name = 'eye_monitor'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='CHAI YI SHAN',
    maintainer_email='s25c1065ne@chibatech.ac.jp',
    description=(
        'A closed-loop ROS 2 pupil tracking and PLR '
        '(Pupillary Light Reflex) monitoring package inspired by EyeLoop.'
    ),
    license='BSD-3-Clause',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'eye_camera_node = eye_monitor.eye_camera_node:main',
            'eye_monitor_node = eye_monitor.eye_monitor_node:main',
        ],
    },
)
