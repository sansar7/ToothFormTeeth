"""The form designed for each tooth type and, where real teeth vary, the form chosen and why.

These texts are the single source of the form descriptions: make_library.py writes them into each tooth_NN.json and
update_docs.py into the tables of docs/METHODS.md. The prevalences behind each choice are recorded with the tooth
(references.py and research/*.json) and listed in its comparison table."""

DESIGNED = {
    'max_central': 'Broad crown with faint labial lobe grooves, a smooth lingual fossa above the cingulum; a pulp wide from side to side with three horns, one canal',
    'max_lateral': 'Rounder incisal angles, deeper lingual fossa with a small pit, slender root whose apex curves distally; two pulp horns, one canal',
    'max_canine': 'One cusp with a labial ridge, a lingual ridge between two fossae, the longest root; a pulp widest just below the cervical line, one canal',
    'max_pm1': 'Two cusps, a central groove that runs over the mesial marginal ridge, a mesial hollow from the crown onto the root, two roots dividing in the middle third, two canals',
    'max_pm2': 'Two nearly equal cusps, a short central groove with fine grooves running into it, one root with one oval canal',
    'max_m1': 'Rhomboid crown, four cusps and a cusp of Carabelli, oblique ridge, three spread roots, four canals (the second mesiobuccal canal joins the first)',
    'max_m2': 'Smaller distolingual cusp, no Carabelli cusp, a weaker oblique ridge, roots closer together and inclined distally, three canals',
    'max_m3': 'Smallest crown, a rounded triangle with a low distolingual cusp and fine wrinkles, roots fused into one grooved, tapering body, three canals',
    'man_central': 'Narrow symmetrical crown with a nearly smooth lingual surface, root flattened mesiodistally, a ribbon-shaped pulp and canal',
    'man_lateral': 'Slightly larger, distoincisal angle rounder, crown turned a little on its root',
    'man_canine': 'Longer, narrower crown, straight mesial outline, cusp tip a little lingual of the root axis, faint cingulum, grooved root',
    'man_pm1': 'Tall buccal cusp, small lingual cusp, a transverse ridge between two fossae, crown tilted lingually, mesiolingual groove, one canal',
    'man_pm2': 'Three cusps with a Y-shaped groove pattern, one canal',
    'man_m1': 'Five cusps, two buccal grooves and a lingual groove, two roots, the mesial one curved distally, three canals',
    'man_m2': 'Four cusps with a cross-shaped groove pattern, roots closer, more parallel and inclined distally, three canals',
    'man_m3': 'Rounded four-cusp crown with a wrinkled table, roots fused and curved distally, two canals',
}

# Where real teeth vary, the one common form that was designed, and why.
_THIRD = ('Crown like a smaller second molar with four cusps; roots fused into one tapering body, %s',
          'Textbook description. Third molars vary more than any other tooth: fused roots were found in 31–37% of the '
          'samples read, and five cusps are about as common as four on the lower third molar in some samples')
CHOSEN = {
    'max_pm1': ('Two roots (buccal and palatal) dividing in the middle third, two canals',
                'The commonest form in most samples (53–66% two-rooted outside East Asian samples) and the textbook form'),
    'max_pm2': ('One root, one oval canal', 'One canal in 55–60%'),
    'man_pm1': ('One lingual cusp, one canal', 'Textbook form; one canal in 63–94%'),
    'man_pm2': ('Three cusps (Y groove pattern), one canal', 'Three-cusp type in 37–54%; one canal in about 98%'),
    'max_m1': ('Cusp of Carabelli present; four canals, the second mesiobuccal canal joining the first',
               'Carabelli trait in 47–71%; second mesiobuccal canal in about 70–76%'),
    'max_m2': ('Four cusps, three separate roots, three canals', 'Second mesiobuccal canal in the minority (23–39% in most samples)'),
    'man_m2': ('Four cusps with a cross-shaped groove pattern, two separate roots, three canals',
               'Four cusps in 72–94%; C-shaped canals are the minority outside East Asian samples'),
    'max_m3': (_THIRD[0] % 'three canals', _THIRD[1]),
    'man_m3': (_THIRD[0] % 'two canals', _THIRD[1]),
}
