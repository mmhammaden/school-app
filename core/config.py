ALL_SUBJECTS = {
    'arabe':                   {'fr': 'Arabe',                    'ar': 'العربية',              'abbr': 'AR'},
    'francais':                {'fr': 'Français',                 'ar': 'الفرنسية',             'abbr': 'FR'},
    'anglais':                 {'fr': 'Anglais',                  'ar': 'الإنجليزية',           'abbr': 'AN'},
    'mathematiques':           {'fr': 'Mathématiques',            'ar': 'الرياضيات',            'abbr': 'MATH'},
    'sciences_naturelles':     {'fr': 'Sciences Naturelles',      'ar': 'العلوم الطبيعية',      'abbr': 'SN'},
    'histoire_geographie':     {'fr': 'Histoire Géographie',      'ar': 'التاريخ والجغرافيا',   'abbr': 'HG'},
    'instruction_religieuse':  {'fr': 'Instruction Religieuse',   'ar': 'التربية الإسلامية',    'abbr': 'IR'},
    'philosophie':             {'fr': 'Philosophie',              'ar': 'الفلسفة',              'abbr': 'PH'},
    'instruction_civique':     {'fr': 'Instruction Civique',      'ar': 'التربية المدنية',      'abbr': 'IC'},
    'physique_chimie':         {'fr': 'Physique Chimie',          'ar': 'الفيزياء والكيمياء',   'abbr': 'PC'},
    'informatique_technologie':{'fr': 'Informatique-Technologie', 'ar': 'المعلوماتية والتكنولوجيا', 'abbr': 'INFO'},
    'legislation':             {'fr': 'Législation',              'ar': 'التشريع',              'abbr': 'LEG'},
}

ASSESSMENT_LABELS = {
    'comp1': 'الامتحان الأول',
    'comp2': 'الامتحان الثاني',
    'comp3': 'الامتحان الثالث',
    'int1':  'الاختبار الأول',
    'int2':  'الاختبار الثاني',
    'int3':  'الاختبار الثالث',
}

DEFAULT_CLASS_SUBJECTS = {
    '1AS': {'arabe': 5, 'francais': 4, 'anglais': 2, 'instruction_religieuse': 3, 'instruction_civique': 1, 'mathematiques': 6, 'sciences_naturelles': 2, 'histoire_geographie': 1, 'informatique_technologie': 2},
    '2AS': {'arabe': 5, 'francais': 4, 'anglais': 2, 'instruction_religieuse': 3, 'instruction_civique': 1, 'mathematiques': 6, 'physique_chimie': 1, 'sciences_naturelles': 2, 'histoire_geographie': 1, 'informatique_technologie': 2},
    '3AS': {'arabe': 5, 'francais': 3, 'anglais': 1, 'instruction_religieuse': 3, 'instruction_civique': 1, 'mathematiques': 5, 'physique_chimie': 2, 'sciences_naturelles': 2, 'histoire_geographie': 2},
    '4AS': {'arabe': 5, 'francais': 3, 'anglais': 1, 'instruction_religieuse': 3, 'instruction_civique': 1, 'mathematiques': 5, 'physique_chimie': 2, 'sciences_naturelles': 2, 'histoire_geographie': 2},
    '5A':  {'arabe': 5, 'francais': 5, 'anglais': 3, 'philosophie': 2, 'instruction_religieuse': 2, 'instruction_civique': 1, 'mathematiques': 2, 'physique_chimie': 2, 'sciences_naturelles': 2, 'histoire_geographie': 4},
    '5C':  {'arabe': 3, 'francais': 3, 'anglais': 2, 'philosophie': 2, 'instruction_religieuse': 2, 'instruction_civique': 1, 'mathematiques': 6, 'physique_chimie': 5, 'sciences_naturelles': 3, 'histoire_geographie': 2},
    '5D':  {'arabe': 3, 'francais': 3, 'anglais': 2, 'philosophie': 2, 'instruction_religieuse': 2, 'instruction_civique': 1, 'mathematiques': 4, 'physique_chimie': 4, 'sciences_naturelles': 6, 'histoire_geographie': 2},
    '5O':  {'arabe': 5, 'francais': 2, 'anglais': 2, 'philosophie': 3, 'instruction_religieuse': 3, 'instruction_civique': 1, 'mathematiques': 2, 'physique_chimie': 2, 'sciences_naturelles': 2, 'histoire_geographie': 3, 'legislation': 4},
    '6A':  {'arabe': 5, 'francais': 5, 'anglais': 3, 'philosophie': 4, 'instruction_religieuse': 2, 'instruction_civique': 1, 'mathematiques': 2, 'physique_chimie': 1, 'sciences_naturelles': 2, 'histoire_geographie': 4},
    '6C':  {'arabe': 2, 'francais': 2, 'anglais': 2, 'philosophie': 2, 'instruction_religieuse': 2, 'instruction_civique': 1, 'mathematiques': 7, 'physique_chimie': 6, 'sciences_naturelles': 3, 'histoire_geographie': 2},
    '6D':  {'arabe': 2, 'francais': 2, 'anglais': 2, 'philosophie': 2, 'instruction_religieuse': 2, 'instruction_civique': 1, 'mathematiques': 4, 'physique_chimie': 6, 'sciences_naturelles': 6, 'histoire_geographie': 2},
    '6O':  {'arabe': 6, 'francais': 2, 'anglais': 1, 'philosophie': 3, 'instruction_religieuse': 3, 'instruction_civique': 1, 'mathematiques': 2, 'physique_chimie': 1, 'sciences_naturelles': 1, 'histoire_geographie': 3, 'legislation': 6},
    '7C':  {'arabe': 3, 'francais': 3, 'anglais': 2, 'instruction_religieuse': 2, 'mathematiques': 8, 'physique_chimie': 7, 'sciences_naturelles': 4},
    '7D':  {'arabe': 2, 'francais': 2, 'anglais': 2, 'instruction_religieuse': 2, 'mathematiques': 6, 'physique_chimie': 7, 'sciences_naturelles': 8},
    '7A':  {'arabe': 6, 'francais': 6, 'anglais': 4, 'philosophie': 5, 'instruction_religieuse': 2, 'mathematiques': 2, 'histoire_geographie': 4},
    '7O':  {'arabe': 6, 'francais': 2, 'philosophie': 4, 'instruction_religieuse': 4, 'mathematiques': 2, 'sciences_naturelles': 2, 'histoire_geographie': 3, 'legislation': 6},
}
