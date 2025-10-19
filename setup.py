from setuptools import setup

setup(
    name="sports_dukes_system",
    version="0.1",
    packages=[
        'sports_dukes_talk_system',
        'sports_dukes_talk_system.app',
        'sports_dukes_talk_system.app.picks',
    ],
    package_dir={
        'sports_dukes_talk_system': 'sports_dukes_talk_system'
    },
)
