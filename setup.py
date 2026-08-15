import os
from setuptools import setup, Extension, find_packages

# Читаем README.md для отображения описания на PyPI
long_description = ""
if os.path.exists("README.md"):
    with open("README.md", "r", encoding="utf-8") as f:
        long_description = f.read()

# Описание C-расширения owl_c
owl_c_module = Extension(
    'owl_c',
    sources=['owl.c', 'win_fix.c'],
    include_dirs=['.'],
    extra_objects=['libraylib.a'] if os.path.exists('libraylib.a') else [],
    libraries=['opengl32', 'gdi32', 'winmm'] if os.name == 'nt' else ['GL', 'm', 'pthread', 'dl', 'rt', 'X11']
)

setup(
    name='owl-ui',
    version='1.0.0',
    license='MPL-2.0',
    author='Muchprow',
    description='A fast, lightweight Python GUI framework with C backend',
    long_description=long_description,
    long_description_content_type='text/markdown',
    packages=find_packages(),
    ext_modules=[owl_c_module],
    include_package_data=True,
    package_data={
        '': ['*.png', '*.ttf'],
        'owl': ['*.png', '*.ttf'],
    },
    classifiers=[
        'Development Status :: 5 - Production/Stable',
        'Intended Audience :: Developers',
        'Programming Language :: Python :: 3',
        'Programming Language :: C',
        'Topic :: Software Development :: User Interfaces',
    ],
    python_requires='>=3.8',
)