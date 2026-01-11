from setuptools import setup

package_name = 'wall_follower_pid'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='zhangtx',
    maintainer_email='2839179020@qq.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
    'console_scripts': [
        'wall_distance_finder = wall_follower_pid.wall_distance_finder:main',
        'control = wall_follower_pid.control:main',
    ],
},

)
