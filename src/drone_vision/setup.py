from glob import glob
from setuptools import setup

setup(
    name='drone_vision',
    version='0.1.0',
    packages=['drone_vision'],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/drone_vision']),
        ('share/drone_vision', ['package.xml']),
        ('share/drone_vision/launch', glob('launch/*.launch.py')),
    ],
    entry_points={'console_scripts': ['qr_detector = drone_vision.qr_detector:main']},
)
