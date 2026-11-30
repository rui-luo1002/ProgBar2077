from setuptools import setup, Extension
import numpy

setup\
(
    name = "progbar2077",
    packages = ["progbar2077"],
    package_dir = {"progbar2077":"./progbar2077_src/"},
    include_package_data = False
)
