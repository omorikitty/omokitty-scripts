# Released under the MIT License. See LICENSE for details.
#
# Auto-generated; do not edit by hand.
"""Asset-package wrapper for ``a-c4315267.omocat.261204`` (bascenev1).

Source files for an asset-package: textures, meshes, sounds, and translated
strings. Publish versions of it for your mods and servers to use.
"""

# ba_meta require api 9
# ba_meta require asset-package 1730

# pylint: disable=useless-suppression
# pylint: disable=too-many-lines
# pylint: disable=too-few-public-methods, disallowed-name

from typing import TYPE_CHECKING

from bacommon.assetpackage import ApverNum

from bascenev1._assetref import AssetGroup, CharacterGroup

from babase import LangStrDir

# a-c4315267.omocat.261204
_ASSET_PACKAGE = ApverNum(1730)

if TYPE_CHECKING:
    from bascenev1._assetref import (
        CharacterHandle,
        MeshHandle,
        SoundHandle,
        TextureHandle,
    )
    from babase import LangStr

    class AudioGroup:
        """
        ::

            audio

            See source for the full asset list.
        """

        test_death1: SoundHandle
        test_fall1: SoundHandle
        test_impact1: SoundHandle
        test_impact2: SoundHandle
        test_jump1: SoundHandle
        test_jump2: SoundHandle
        test_jump3: SoundHandle
        test_jump4: SoundHandle

    class MeshesGroup:
        """
        ::

            mesh

            See source for the full asset list.
        """

        paige_fore_arm: MeshHandle
        paige_hand: MeshHandle
        paige_head: MeshHandle
        paige_lower_leg: MeshHandle
        paige_toe: MeshHandle
        paige_torso: MeshHandle
        paige_upper_arm: MeshHandle
        paige_upper_leg: MeshHandle

    class StringGroup:
        """
        ::

            string

            See source for the full asset list.
        """

        #: ::
        #:
        #:     string from paige
        #:
        #:     English: "Paige"
        paige: LangStr

    class TexturesGroup:
        """
        ::

            textures

            See source for the full asset list.
        """

        paige_icon_mask: TextureHandle
        paige_icon_texture: TextureHandle
        paige_tex_mask: TextureHandle
        paige_texture: TextureHandle

    class CharactersGroup:
        """Character-group type; see source for the full list."""

        paige: CharacterHandle

    #: The ``audio`` group - 8 assets (``test_death1``, ``test_fall1``,
    #: ``test_impact1``, ``test_impact2``, ``test_jump1``, and 3 more). Full
    #: list in source.
    audio: AudioGroup

    #: The ``meshes`` group - 8 assets (``paige_fore_arm``, ``paige_hand``,
    #: ``paige_head``, ``paige_lower_leg``, ``paige_toe``, and 3 more). Full
    #: list in source.
    meshes: MeshesGroup

    #: The ``string`` group - 1 string (``paige``). Full list in source.
    string: StringGroup

    #: The ``textures`` group - 4 assets (``paige_icon_mask``,
    #: ``paige_icon_texture``, ``paige_tex_mask``, ``paige_texture``). Full list
    #: in source.
    textures: TexturesGroup

    #: The ``characters`` group - 1 character (``paige``). Full list in source.
    characters: CharactersGroup

_TREE = {
    'audio': {
        'test_death1': 's',
        'test_fall1': 's',
        'test_impact1': 's',
        'test_impact2': 's',
        'test_jump1': 's',
        'test_jump2': 's',
        'test_jump3': 's',
        'test_jump4': 's',
    },
    'meshes': {
        'paige_fore_arm': 'm',
        'paige_hand': 'm',
        'paige_head': 'm',
        'paige_lower_leg': 'm',
        'paige_toe': 'm',
        'paige_torso': 'm',
        'paige_upper_arm': 'm',
        'paige_upper_leg': 'm',
    },
    'string': {'paige': ()},
    'textures': {
        'paige_icon_mask': 't',
        'paige_icon_texture': 't',
        'paige_tex_mask': 't',
        'paige_texture': 't',
    },
}

_CHARACTERS = {
    'characters': {
        'paige': (
            (
                '{"b":{"ct":{"a":1730,"n":"textures/paige_texture"},'
                '"cm":{"a":1730,"n":"textures/paige_tex_mask"},'
                '"mh":{"a":1730,"n":"meshes/paige_head"},'
                '"mt":{"a":1730,"n":"meshes/paige_torso"},'
                '"mua":{"a":1730,"n":"meshes/paige_upper_arm"},'
                '"mul":{"a":1730,"n":"meshes/paige_upper_leg"},'
                '"mll":{"a":1730,"n":"meshes/paige_lower_leg"},'
                '"mto":{"a":1730,"n":"meshes/paige_toe"},'
                '"mfa":{"a":1730,"n":"meshes/paige_fore_arm"},'
                '"mhn":{"a":1730,"n":"meshes/paige_hand"},'
                '"sj":[{"a":1730,"n":"audio/test_jump1"},{"a":1730,'
                '"n":"audio/test_jump2"},{"a":1730,'
                '"n":"audio/test_jump3"},{"a":1730,'
                '"n":"audio/test_jump4"}],"sa":[{"a":1730,'
                '"n":"audio/test_jump1"},{"a":1730,'
                '"n":"audio/test_jump2"},{"a":1730,'
                '"n":"audio/test_jump3"},{"a":1730,'
                '"n":"audio/test_jump4"}],"si":[{"a":1730,'
                '"n":"audio/test_impact1"},{"a":1730,'
                '"n":"audio/test_impact2"}],"sd":[{"a":1730,'
                '"n":"audio/test_death1"}],"sp":[{"a":1730,'
                '"n":"audio/test_jump1"},{"a":1730,'
                '"n":"audio/test_jump2"},{"a":1730,'
                '"n":"audio/test_jump3"},{"a":1730,'
                '"n":"audio/test_jump4"}],"sf":[{"a":1730,'
                '"n":"audio/test_fall1"}],"cl":[0.6,0.0,0.6],"hl":[1.0,1.0,'
                '1.0],"le":"n","re":"n","rs":0.0}}'
            ),
            (
                '{"j":"{\\"b\\":{\\"tx\\":{\\"a\\":1730,'
                '\\"n\\":\\"textures/paige_icon_texture\\"},'
                '\\"cm\\":{\\"a\\":1730,'
                '\\"n\\":\\"textures/paige_icon_mask\\"},\\"cl\\":[0.6,0.0,'
                '0.6],\\"hl\\":[1.0,1.0,1.0]}}","_t":"ci"}'
            ),
            'string/paige',
        ),
    },
}


if not TYPE_CHECKING:
    audio = AssetGroup(_ASSET_PACKAGE, _TREE['audio'], 'audio')
    meshes = AssetGroup(_ASSET_PACKAGE, _TREE['meshes'], 'meshes')
    string = LangStrDir(_ASSET_PACKAGE, _TREE['string'], 'string')
    textures = AssetGroup(_ASSET_PACKAGE, _TREE['textures'], 'textures')
    characters = CharacterGroup(
        _ASSET_PACKAGE, _CHARACTERS['characters'], 'characters'
    )
