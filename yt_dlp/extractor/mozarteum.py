from .common import InfoExtractor
from ..utils import int_or_none, str_or_none, traverse_obj


class MozarteumBaseIE(InfoExtractor):
    @staticmethod
    def _get_persons(work_info: dict):
        def get_person_name(person: dict):
            return (person.get('firstName', '') + ' ' + person.get('lastName', '')).strip()

        return traverse_obj(
            work_info,
            {
                'artists': ('persons', ..., {get_person_name}, {str}, filter),
                'composers': (
                    'persons',
                    lambda _, v: traverse_obj(v, ('role', 'role_mei')) == 'composer',
                    {get_person_name},
                    {str},
                    filter,
                ),
                'genres': ('genres', ..., 'lang', 'EN', {str}, filter),
            },
        )

    @staticmethod
    def _get_title(info, parent_id: int | None = None, lang: str = ''):
        kv_title = (
            traverse_obj(info, ('kv_title', 'lang', (lang.upper(), 'EN', 'DE'), any, {str}))
            .replace('\r\n', ' - ')
            .replace('$', '')
        )
        if kv_title:
            return kv_title

        movmnr, movmnr_suff = traverse_obj(
            info,
            (
                'is_partof',
                0 if parent_id is None else (lambda _, v: v['work_id'] == parent_id, any),
                ('movmnr', 'movmnr_suff'),
            ),
        )
        movement, vocal_title, tempo = traverse_obj(info, (('movement', 'vocal_title', 'tempo'),))

        title = movement
        if movmnr:
            title = movmnr + movmnr_suff + '. ' + title

        if movement and vocal_title:
            title += ': '

        title += vocal_title

        if (movement or vocal_title) and tempo:
            title += ' - '

        title += tempo

        return title

    def _process_entry_info(self, entry_info: dict, parent_id: int | None = None):
        filename = traverse_obj(entry_info, ('audio', 'filename', {str_or_none}))
        if filename is None:
            # (f'This work(-part) has no audio available')
            return None

        title = self._get_title(entry_info, parent_id)

        movmnr, movmnr_suff = traverse_obj(
            entry_info,
            (
                'is_partof',
                0 if parent_id is None else (lambda _, v: v['work_id'] == parent_id, any),
                ('movmnr', 'movmnr_suff'),
            ),
        )

        kwargs = self._get_persons(entry_info)
        if movmnr:
            kwargs['track_number'] = int_or_none(movmnr)
            kwargs['track_id'] = str_or_none(movmnr + movmnr_suff)

        return {
            'ext': 'mp3',
            'vcodec': 'none',
            'id': traverse_obj(entry_info, ('work_id', {str_or_none})),
            'url': f'https://dme.mozarteum.at/DME/objs/audiorecs/{filename}',
            'title': title,
            'track': title,
            **kwargs,
        }

    def _flatten_work(self, work_info: dict, parent_id: int | None = None) -> list:
        work_id = traverse_obj(work_info, 'work_id', {int})

        entries = []
        # sometimes, the parent and one of its children point to the same audio file, but with different IDs
        # in this case, the child entry should be selected because it has better metadata
        parent_url = traverse_obj(work_info, ('audio', 'filename', {str_or_none}))
        seen_parent_url = False

        for child_id in traverse_obj(work_info, ('has_parts', ..., 'work_id', {int})):
            child_info = self._download_json(
                f'https://dme.mozarteum.at/digital-editions/api/work-info/{child_id}', child_id,
            )

            if not seen_parent_url:
                child_url = traverse_obj(child_info, ('audio', 'filename', {str_or_none}))
                if child_url == parent_url:
                    seen_parent_url = True

            entries += self._flatten_work(child_info, work_id)

        if not seen_parent_url:
            processed = self._process_entry_info(work_info, parent_id)
            if processed is not None:
                entries = [processed, *entries]

        return entries

    def _real_extract(self, url):
        work_id = self._match_id(url)
        work_info = self._download_json(f'https://dme.mozarteum.at/digital-editions/api/work-info/{work_id}', work_id)

        entries = self._flatten_work(work_info)

        # supported values: en (english), de (german)
        lang = self._configuration_arg('lang', ie_key='mozarteum', default=('',))[-1]

        # TODO: respect no_playlist/yes_playlist setting

        if len(entries) > 1:
            return {
                '_type': 'playlist',
                'id': str(work_id),
                'title': self._get_title(work_info, lang=lang),
                'entries': entries,
                **self._get_persons(work_info),
            }
        else:
            return entries[0]


class MozarteumKvIE(MozarteumBaseIE):
    _VALID_URL = r'https?://(?:www\.)?kv\.mozarteum\.at(?:/[a-z]{2})?/work/(?:[a-z\-]+-)?(?P<id>\d{4,})'
    _TESTS = [
        {
            'url': 'https://kv.mozarteum.at/de/work/eine-kleine-nachtmusik-6049',
            'info_dict': {
                'id': '6049',
                'title': 'Eine kleine Nachtmusik [A Little Night Music] - Divertimento in G for strings (fragment)',
                'composers': ['Wolfgang Amadé Mozart'],
                'artists': ['Wolfgang Amadé Mozart'],
                'genres': ['Serenade Music (Serenade)', 'Serenade'],
            },
            'playlist_count': 4,
        },
        {
            'url': 'https://kv.mozarteum.at/de/work/menuetto-6052',
            'md5': 'a8ce1ab995048d16bbd6ecdb3a003966',
            'info_dict': {
                'id': '6052',
                'ext': 'mp3',
                'title': '4. Menuetto',
                'composers': ['Wolfgang Amadé Mozart'],
                'artists': ['Wolfgang Amadé Mozart'],
                'genres': ['Serenade Music (Serenade)', 'Serenade'],
                'track': '4. Menuetto',
                'track_number': 4,
                'track_id': '4',
            },
        },
        {
            'url': 'https://kv.mozarteum.at/de/work/die-zauberflote-7137?tab=structure',
            'info_dict': {
                'id': '7137',
                'title': 'Die Zauberflöte (The Magic Flute) - Singspiel ("Grand opera“) in 2 acts',
                'genres': ['Theatral Works (German Opera)'],
            },
            'playlist_count': 38,
        },
        {
            'url': 'https://kv.mozarteum.at/de/work/introduction-zu-hilfe-zu-hilfe-sonst-bin-ich-verloren-7146',
            'info_dict': {
                'id': '7146',
                'title': '1. Introduction: Zu Hilfe! zu Hilfe! sonst bin ich verloren - Allegro – Allegretto – Allegro',
                'composers': ['Wolfgang Amadé Mozart'],
                'artists': ['Wolfgang Amadé Mozart'],
                'genres': ['Vocal Music (Quartet)'],
            },
            'playlist_count': 2,
        }, {
            'url': 'https://kv.mozarteum.at/de/work/eine-kleine-nachtmusik-6049',
            'info_dict': {
                'id': '6049',
                'title': 'Eine kleine Nachtmusik - Divertimento in G für Streichinstrumente (Fragment)',
                'composers': ['Wolfgang Amadé Mozart'],
                'artists': ['Wolfgang Amadé Mozart'],
                'genres': ['Serenade Music (Serenade)', 'Serenade'],
            },
            'playlist_count': 4,
            'params': {
                'extractor_args': {
                    'mozarteum': {
                        'lang': ['de'],
                    },
                },
            },
        },
    ]


class MozarteumDmeIE(MozarteumBaseIE):
    _VALID_URL = (
        r'https?://(?:www\.)?dme\.mozarteum\.at/kv/app/source/opusDetailISM.html\?(?:[^#]+&)?workID=(?P<id>\d{4,})'
    )
    _TESTS = [
        {
            'url': 'https://dme.mozarteum.at/kv/app/source/opusDetailISM.html?workID=6049&lang=de',
            'info_dict': {
                'id': '6049',
                'title': 'Eine kleine Nachtmusik [A Little Night Music] - Divertimento in G for strings (fragment)',
                'composers': ['Wolfgang Amadé Mozart'],
                'artists': ['Wolfgang Amadé Mozart'],
                'genres': ['Serenade Music (Serenade)', 'Serenade'],
            },
            'playlist_count': 4,
        },
        {
            'url': 'https://dme.mozarteum.at/kv/app/source/opusDetailISM.html?workID=6050&lang=de',
            'md5': '88e4723c1c631a88adc627d09223b207',
            'info_dict': {
                'id': '6050',
                'ext': 'mp3',
                'title': '1. Allegro',
                'composers': ['Wolfgang Amadé Mozart'],
                'artists': ['Wolfgang Amadé Mozart'],
                'genres': ['Serenade Music (Serenade)', 'Serenade'],
                'track': '1. Allegro',
                'track_number': 1,
                'track_id': '1',
            },
        },
        {
            'url': 'https://dme.mozarteum.at/kv/app/source/opusDetailISM.html?workID=7137&lang=de',
            'info_dict': {
                'id': '7137',
                'title': 'Die Zauberflöte (The Magic Flute) - Singspiel ("Grand opera“) in 2 acts',
                'genres': ['Theatral Works (German Opera)'],
            },
            'playlist_count': 38,
        },
        {
            'url': 'https://kv.mozarteum.at/de/work/introduction-zu-hilfe-zu-hilfe-sonst-bin-ich-verloren-7146',
            'info_dict': {
                'id': '7146',
                'title': '1. Introduction: Zu Hilfe! zu Hilfe! sonst bin ich verloren - Allegro – Allegretto – Allegro',
                'composers': ['Wolfgang Amadé Mozart'],
                'artists': ['Wolfgang Amadé Mozart'],
                'genres': ['Vocal Music (Quartet)'],
            },
            'playlist_count': 2,
        },
    ]
