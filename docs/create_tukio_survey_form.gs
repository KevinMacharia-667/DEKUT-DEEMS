/**
 * Tukio – Campus Events Survey (Google Apps Script generator)
 *
 * Generates the complete 4-section, 11-question (+1 optional) Google Form
 * matching docs/tukio_survey_form_template.pdf and backend/survey_import.py.
 *
 * How to run:
 *   1. Open https://script.google.com and click "New project".
 *   2. Delete the placeholder code, paste this entire file, and click Save.
 *   3. Click Run -> select "createTukioSurveyForm" -> authorize Google Forms access.
 *   4. Open Execution Log at the bottom to copy the Edit URL and Responder URL.
 *
 * Optional post-run UI toggles (not exposed in Google Apps Script FormApp):
 *   - Q5 (topics) & Q8 (motivations): three-dot menu -> Shuffle option order
 *   - Q10 & Q11 (event grids): three-dot menu -> Shuffle row order
 */
function createTukioSurveyForm() {
  const form = FormApp.create('Tukio – Campus Events Survey');

  // Anonymous survey settings
  form
    .setTitle('Tukio – Campus Events Survey')
    .setDescription(
      'This short survey (about 3 minutes) helps a DeKUT final-year project ' +
      'build better campus event recommendations. It is anonymous: we do not ' +
      'collect names or emails, and answers are only used in aggregate.'
    )
    .setCollectEmail(false)
    .setLimitOneResponsePerUser(false)
    .setShowLinkToRespondAgain(true);

  try {
    form.setRequireLogin(false);
  } catch (e) {
    // Only applicable on Google Workspace domains; safe to ignore on personal Gmail.
  }

  // ── Section 1 of 4: Consent ─────────────────────────────────────────
  form
    .addSectionHeaderItem()
    .setTitle('Section 1 of 4 · Consent');

  const q1 = form
    .addCheckboxItem()
    .setTitle('Do you agree to take part?')
    .setRequired(true);
  q1.setChoices([
    q1.createChoice(
      'I agree that my anonymous answers may be used for a DeKUT final-year project on campus event recommendations.'
    ),
  ]);
  q1.setValidation(
    FormApp.createCheckboxValidation()
      .setHelpText('Please tick the box to confirm your consent.')
      .requireSelectAtLeast(1)
      .build()
  );

  // ── Section 2 of 4: About you ───────────────────────────────────────
  form
    .addPageBreakItem()
    .setTitle('About you');

  const q2 = form
    .addListItem()
    .setTitle('Which school are you in?')
    .setRequired(true);
  q2.setChoiceValues([
    'School of Computer Science & IT',
    'School of Engineering',
    'School of Business',
    'School of Science & Applied Tech',
    'Health Sciences',
    'Other',
  ]);

  const q3 = form
    .addMultipleChoiceItem()
    .setTitle('Year of study')
    .setRequired(true);
  q3.setChoiceValues([
    '1st year',
    '2nd year',
    '3rd year',
    '4th year',
    '5th year',
    'Postgraduate',
  ]);

  // ── Section 3 of 4: Interests and habits ────────────────────────────
  form
    .addPageBreakItem()
    .setTitle('Interests and habits');

  const q4 = form
    .addCheckboxItem()
    .setTitle('Which kinds of campus events interest you?')
    .setRequired(true);
  q4.setChoiceValues([
    'Tech',
    'Academic',
    'Career',
    'Social',
    'Sports',
    'Workshops',
    'Cultural',
  ]);
  q4.setValidation(
    FormApp.createCheckboxValidation()
      .setHelpText('Please select at least 3 event kinds.')
      .requireSelectAtLeast(3)
      .build()
  );

  const q5 = form
    .addCheckboxItem()
    .setTitle('Pick up to 5 specific topics you care about most')
    .setRequired(true);
  q5.setChoiceValues([
    'Python',
    'AI',
    'Data science',
    'Cybersecurity',
    'Web development',
    'Mobile apps',
    'Research',
    'Seminars',
    'Mathematics',
    'Internships',
    'Entrepreneurship',
    'Startups',
    'Mentorship',
    'Football',
    'Fitness',
    'Basketball',
    'Music',
    'Dance',
    'Film',
    'Theatre',
    'Networking',
    'Games',
    'Hands-on training',
    'Certifications',
  ]);
  q5.setValidation(
    FormApp.createCheckboxValidation()
      .setHelpText('Please pick at most 5 topics.')
      .requireSelectAtMost(5)
      .build()
  );

  const q6 = form
    .addMultipleChoiceItem()
    .setTitle('About how many campus events do you attend in a month?')
    .setRequired(true);
  q6.setChoiceValues(['0', '1–2', '3–5', '6 or more']);

  form
    .addCheckboxGridItem()
    .setTitle('When are you usually free for events?')
    .setRows(['Weekdays', 'Weekends'])
    .setColumns(['Morning', 'Afternoon', 'Evening'])
    .setRequired(false);

  const q8 = form
    .addCheckboxItem()
    .setTitle('What usually makes you decide to go to an event?')
    .setRequired(true);
  q8.setChoiceValues([
    'The topic itself',
    'Friends are going',
    "It's popular / lots of people going",
    'Career or CV benefit',
    'Certificate',
    'Free food',
    "It's close to my classes",
  ]);

  const q9 = form
    .addMultipleChoiceItem()
    .setTitle('Would you attend an event organised by a different school or faculty?')
    .setRequired(true);
  q9.setChoiceValues(['Often', 'Sometimes', 'Rarely']);

  // ── Section 4 of 4: Would you attend? ───────────────────────────────
  form
    .addPageBreakItem()
    .setTitle('Would you attend?')
    .setHelpText(
      'Imagine each event is happening this week. Would you go? There are no right answers; go with your first instinct.'
    );

  form
    .addGridItem()
    .setTitle('Would you attend these events? (part 1 of 2)')
    .setRows([
      'DeKUT Hackathon 2026 · Sat 09:00 · RC Computer Lab 1 (RCCL1)',
      'AI & Ethics Panel · Wed 16:00 · IT Hub (RC)',
      'Python for Beginners · Tue 14:00 · RC Computer Lab 1 (RCCL1)',
      'Cybersecurity Essentials · Thu 17:00 · Postgraduate Lab (RC)',
      'Research Methods Seminar · Mon 10:00 · Postgraduate Lab (RC)',
      'Journal Club: AI in Medicine · Fri 18:00 · Sciences Library (RC)',
      'Mock Interview Day · Wed 09:00 · SOB Room 17',
      'Tech Internship Fair · Thu 11:00 · SOB Room 5',
    ])
    .setColumns(['Definitely', 'Maybe', 'No'])
    .setRequired(true);

  form
    .addGridItem()
    .setTitle('Would you attend these events? (part 2 of 2)')
    .setRows([
      'Entrepreneurship Bootcamp · Sat 10:00 · SOB Room 20',
      'Inter-Faculty Football Tournament · Sat 14:00 · Sports Grounds',
      'Campus Marathon 2026 · Sun 07:00 · Sports Grounds',
      'DeKUT Music Fest · Fri 19:00 · Nellion Dome (RC)',
      'Poetry Slam Night · Thu 18:30 · Nellion Dome (RC)',
      "Freshers' Welcome Mixer · Fri 17:00 · Freedom Hall (SOB)",
      'Board Games Afternoon · Sun 15:00 · Nellion Dome (RC)',
      'Web Development Bootcamp · Sat 13:00 · RC Computer Lab 2 (CL2)',
    ])
    .setColumns(['Definitely', 'Maybe', 'No'])
    .setRequired(true);

  form
    .addTextItem()
    .setTitle('An event you wish existed on campus (optional)')
    .setRequired(false);

  Logger.log('Form created!');
  Logger.log('Edit URL:      ' + form.getEditUrl());
  Logger.log('Shareable URL: ' + form.getPublishedUrl());
}
