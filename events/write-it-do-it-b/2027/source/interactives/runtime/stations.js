'use strict';

const stations = [
  {
    id: 'bridge',
    title: 'Offset bridge',
    material: 'Snap blocks',
    summary: 'Trace two identical supports, an offset span and connections at three different levels.',
    kit: [
      'One 8 × 8 stud baseplate with a small removable blue tape mark at the near-left corner of its edge. Prepare the same mark on both baseplates.',
      'Bricks: one red 2 × 4, two blue 2 × 2, one white 1 × 2, one black 1 × 1 and one red 1 × 2.',
      'Plates: one yellow 1 × 4, one green 1 × 2 and one red 1 × 2. The red 1 × 2 brick is a spare.',
    ],
    setup: [
      'Place the base studs up with the marked corner at the near left. Read rows from near to far and columns from left to right. Number each from 1 to 8.',
      'Use the parts and exact stud positions in the scoring key. The yellow span engages the left support at column 3 and the right support at columns 5 and 6. Its underside crosses the open fourth column.',
      'Prepare one built model and one loose kit. Let the writer view the model from the marked side, then offer another view if needed. Keep hands off the model for this rehearsal.',
    ],
    rubricIntro: 'Use the base mark to restore the judging frame. Judge stud locations exactly. For each same-color support, assign a different piece to the left and right groups. For connection credit, check the specified contact pattern on the actual host even if that host is misplaced.',
    rubric: [
      ['Base', ['8 × 8 size', 'Studs face up']],
      ['Large red brick', ['Red', '2 × 4 brick', 'Near-left footprint at row 2, column 2', 'Long axis left to right', 'Pressed into the base']],
      ['Left blue support', ['Blue', '2 × 2 brick', 'Near-left footprint at row 5, column 2', 'Pressed into the base']],
      ['Right blue support', ['Blue', '2 × 2 brick', 'Near-left footprint at row 5, column 5', 'Pressed into the base']],
      ['Yellow span', ['Yellow', '1 × 4 plate', 'Starts at row 5, column 3 in the base view', 'Long axis left to right', 'Left end engages near-right stud of left support', 'Right two studs engage both near studs of right support']],
      ['Green cap', ['Green', '1 × 2 plate', 'Covers row 5, columns 4 and 5 in the base view', 'Pressed onto middle two studs of yellow span']],
      ['White top brick', ['White', '1 × 2 brick', 'Covers row 2, columns 4 and 5 in the base view', 'Pressed onto two rightmost near-edge studs of large red brick']],
      ['Black top brick', ['Black', '1 × 1 brick', 'Over row 6, column 6 in the base view', 'Pressed onto back-right stud of right blue support']],
      ['Small red plate', ['Red', '1 × 2 plate', 'Starts at row 7, column 3 in the base view', 'Long axis near to far', 'Pressed directly into the base']],
    ],
  },
  {
    id: 'clips',
    title: 'Clipped layers',
    material: 'Cardstock and binder clips',
    summary: 'Transfer the same skills to a model with clipped corners, concealed overlaps and asymmetric clip handles.',
    kit: [
      'Use cardstock of roughly 200–300 g/m² for every piece. Cut two identical sets. Each base is ivory, 140 × 90 mm, with a 15 × 15 mm corner cut diagonally from the far left and a 4 mm dot on its top at 127 mm right and 5 mm inward from its near-left bounding corner.',
      'Each set needs one 100 × 25 mm teal card, one 70 × 30 mm amber card, one 90 × 30 mm blue card and one 40 × 35 mm coral card. Add a 70 × 30 mm blue spare. Draw a small filled black triangle centered 8 mm inward from one short end of the amber card on one face only.',
      'Include two 15 mm black binder clips and one 19 mm silver binder clip per set. For the far clip, check that its jaws reach no farther than 9 mm in from the card edge when fully seated. Supply the clipped model to the writer and the other set loose to the builder.',
    ],
    setup: [
      'Set the base landscape with the clipped corner far left and dot near right. For setup and scoring, measure x rightward and y inward from the near-left corner. A card origin means its near-left corner in this judging frame.',
      'Place the teal card at x10, y0 and the amber card at x110, y10. The amber long axis runs near to far with its marked end toward you and mark up. Place the coral card at x100, y55 above amber. Put the blue card at x50, y50 over the other two at the right edge. The coral strip shows for 10 mm past the far blue edge.',
      'Clip the near edge at x30 with one black clip. Clip the right edge at y67 with the silver clip, upper handle folded onto the blue card and lower handle extending outward. Clip the far edge at x124 with the other black clip. Leave both handles of each black clip extending outward.',
      'Keep the completed model on a table. Offer the writer an overhead and edge view without moving its layers. Keep the grading ruler at the scoring table.',
    ],
    rubricIntro: 'Check each listed dimension and position against the physical model. Allow ±3 mm on positions and card offsets, including from the base edges. Match short and long axes by eye. Assess layer order and clip contacts separately where possible.',
    rubric: [
      ['Ivory base', ['Ivory 140 × 90 mm piece', 'Dot up', 'Clipped corner far left and dot near right']],
      ['Teal card', ['Teal 100 × 25 mm piece', 'Near-left corner at x10, y0', 'Long axis left to right', 'Held with base by near clip']],
      ['Amber card', ['Amber 70 × 30 mm piece', 'Near-left corner at x110, y10', 'Long axis near to far', 'Triangle face up at near end', 'Below coral at the right-edge overlap']],
      ['Coral card', ['Coral 40 × 35 mm piece', 'Near-left corner at x100, y55', 'Long axis left to right', 'Below blue at the right-edge overlap']],
      ['Blue card', ['Blue 90 × 30 mm piece', 'Near-left corner at x50, y50', 'Long axis left to right', 'Top card at the right-edge overlap']],
      ['Near clip', ['Black 15 mm clip', 'Seated on near edge at x30', 'Both handles extend outward', 'Grips base and teal only']],
      ['Right clip', ['Silver 19 mm clip', 'Seated on right edge at y67', 'Upper handle folded inward', 'Lower handle extends outward', 'Grips base, amber, coral and blue']],
      ['Far clip', ['Black 15 mm clip', 'Seated on far edge at x124', 'Both handles extend outward', 'Grips base and coral only']],
    ],
  },
];
