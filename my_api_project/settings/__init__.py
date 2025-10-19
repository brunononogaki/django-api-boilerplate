# Import all settings modules in the correct order
# flake8: noqa
import os

from .environment import *  # isort:skip
from .installed_apps import *  # isort:skip
from .middlewares import *  # isort:skip

from .assets import *
from .databases import *
from .i18n import *
from .rest_framework import *
from .security import *
from .templates import *
from .logging import *
from .messages import *