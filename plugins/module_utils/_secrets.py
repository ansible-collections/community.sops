# Copyright (c) 2026 Felix Fontein <felix@fontein.de>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import absolute_import, division, print_function
__metaclass__ = type


try:
    from collections.abc import Sequence, Mapping
    string_type = str
    int_types = (int,)
except ImportError:
    # Python 2 compat
    # pylint: disable-next=ansible-bad-import-from,deprecated-class
    from collections import Sequence, Mapping  # type: ignore[attr-defined]
    # pylint: disable-next=undefined-variable
    string_type = unicode  # type: ignore[misc,name-defined]
    # pylint: disable-next=undefined-variable
    int_types = (int, long)  # type: ignore[assignment,name-defined]


try:
    from ansible.module_utils.secrets import register_secret, register_secrets  # type: ignore[import-not-found]

    HAS_SECRETS_API = True
except ImportError:
    HAS_SECRETS_API = False


def _collect_recursively(value, collected_values, int_to_string):
    if isinstance(value, Mapping):
        for v in value.values():
            _collect_recursively(v, collected_values, int_to_string=int_to_string)
    elif isinstance(value, string_type):
        collected_values.append(value)
    elif isinstance(value, Sequence):
        for v in value:
            _collect_recursively(v, collected_values, int_to_string=int_to_string)
    elif int_to_string and isinstance(value, int_types) and not isinstance(value, bool):
        collected_values.append(string_type(value))


def mark_values_as_secrets(value, int_to_string=False):
    """Register all strings appearing in the (potentially nested) data structure ``value`` as secrets."""
    if HAS_SECRETS_API:
        collected_values = []
        _collect_recursively(value, collected_values, int_to_string=int_to_string)
        if collected_values:
            register_secrets(collected_values)
    return value


def mark_as_secret(value):  # type: (string_type) -> string_type
    """Register a string as a secret."""
    if HAS_SECRETS_API:
        value = register_secret(value)
    return value
