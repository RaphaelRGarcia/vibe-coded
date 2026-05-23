const fs = require('fs');
const path = require('path');

const dir = path.join(__dirname, 'content');
const files = ['modules_1_3', 'modules_4_6', 'modules_7_9', 'modules_10_12'];

files.forEach(f => {
  try {
    const raw = fs.readFileSync(path.join(dir, f + '.json'), 'utf8');
    const d = JSON.parse(raw);
    const keys = Object.keys(d);
    console.log(f + ': keys=' + keys.join(','));
    keys.forEach(k => {
      const m = d[k];
      const secs = (m.lesson && m.lesson.sections) ? m.lesson.sections.length : 0;
      const quiz = m.quiz ? m.quiz.length : 0;
      const kp = (m.lesson && m.lesson.keyPoints) ? m.lesson.keyPoints.length : 0;
      const ex = (m.lesson && m.lesson.practicalExercises) ? m.lesson.practicalExercises.length : 0;
      console.log('  Mod ' + k + ': ' + secs + ' sections, ' + quiz + ' quiz, ' + kp + ' keyPoints, ' + ex + ' exercises');
    });
  } catch (e) {
    console.log(f + ': ERROR - ' + e.message);
  }
});
