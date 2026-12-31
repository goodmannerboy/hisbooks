/* 히즈클래스 · OMR 채점의 연습 서버 (12-30 · OM1) — class-mock.js 가 주소에 ?omr=1 이 있을 때만 읽음 · ES5 · window.LecMockOmr(H)
   함수 · 답의 꼴 · 규칙은 class-setup.sql OM1 절과 같게 맞춤(다르면 SQL 이 기준) · ?omr=0 이거나 없으면 이 파일을 아예 안 읽음 = 함수가 없는 서버(404)
   - 지문 · 보기 · 정답은 모두 여기서 새로 지은 글(실제 시험의 지문 · 보기 · 정답이 아님). 회차 이름은 연습 듣기 자료의 이름을 따름
   - 저장 d.om = {key 정답 묶음, omr 과제, tr {'과제|학생': 답}, chk {'과제|학생': 확인 시험}, made [학생 한 명에게 만들어 준 새 지문 시험지와 틀린 어휘 세트], skip} · 지문 카드는 저장하지 않고 이 파일에만 있음
   - 과제(김하늘이 보는 것): O1 전체(시작 전 · 70분) · O2 독해만(푸는 중) · O3 전체(채점함 · 오답이 남음) · O4 문제집(시계 없음 · 다 함) · O5 확인 시험이 열림 · O6 = 고2 B반만(김하늘에게 안 보임)
   - SF1(12-31) 스스로 풀기 = 주소의 oself: h 고등(회차 여섯) · m 종이 없는 시험(아래 TQ · 새로 지은 짧은 글 · 듣기 다섯) · 0 볼 시험이 없는 학생 · 없으면 옛 서버(self 칸도 lec_omr_self 도 없음)
     oself 가 있으면 과제 여섯은 넣지 않음(oas=1 이면 함께 넣음)
   - 시험 손잡이 LecMock.omr = {ids, Q 카드, keys, key(id), back(과제, 학생, 초) 시각을 앞으로 당김, age(과제, 학생, 날) 확인 시험 날짜를 당김, md5} */
(function (w) {
  'use strict';

  /* ================================================================ 지문 카드(새로 지은 글) */
  var OP = { gist: '다음 글의 요지로 가장 적절한 것은?', order: '주어진 글 다음에 이어질 글의 순서로 가장 적절한 것은?', ins: '글의 흐름으로 보아, 주어진 문장이 들어가기에 가장 적절한 곳은?', blank: '다음 빈칸에 들어갈 말로 가장 적절한 것은?',
    goal: '다음 글의 목적으로 가장 적절한 것은?', claim: '다음 글에서 필자가 주장하는 바로 가장 적절한 것은?', topic: '다음 글의 주제로 가장 적절한 것은?', title: '다음 글의 제목으로 가장 적절한 것은?', gram: '다음 글의 밑줄 친 부분 중, 어법상 틀린 것은?',
    word: '다음 글의 밑줄 친 부분 중, 문맥상 낱말의 쓰임이 적절하지 않은 것은?', odd: '다음 글에서 전체 흐름과 관계 없는 문장은?', sum: '다음 글의 내용을 한 문장으로 요약하고자 한다. 빈칸 (A), (B)에 들어갈 말로 가장 적절한 것은?',
    title2: '윗글의 제목으로 가장 적절한 것은?', word2: '밑줄 친 부분 중에서 문맥상 낱말의 쓰임이 적절하지 않은 것은?' };
  var OO = ['(A)-(C)-(B)', '(B)-(A)-(C)', '(B)-(C)-(A)', '(C)-(A)-(B)', '(C)-(B)-(A)'];
  function pos(t, x) { var i = t.indexOf(x); if (i < 0 || t.indexOf(x, i + 1) >= 0) throw new Error('mock-omr: «' + x + '» 자리 = 하나가 아님 · ' + t); return [i, i + x.length]; }
  /* 지은 글 → 지문 카드(설계서 3절). s 문장은 «|» 로 나눔 · v «낱말:뜻/틀린 뜻/틀린 뜻» · ul · m · cl · cw 는 글로 적고 자리는 여기서 셈(그 문장에 한 번만 나오는 말) */
  function card(x) {
    var c = {}, k;
    c.s = x.s.split('|');
    if (x.gv) c.gv = x.gv.split('|');
    if (x.fn) c.fn = x.fn;
    c.st = x.st; c.o = x.o || [];
    if (x.b != null) c.b = x.b;
    if (x.ul) c.ul = [x.ul[0]].concat(pos(c.s[x.ul[0]], x.ul[1]));
    if (x.m) c.m = x.m.map(function (y) { return [y[0]].concat(pos(c.s[y[0]], y[1])); });
    if (x.n5) c.n5 = x.n5;
    if (x.blk) { c.blk = x.blk; c.cl = {}; for (k in x.cl) if (x.cl.hasOwnProperty(k)) c.cl[k] = pos(c.s[x.blk[k][0]], x.cl[k]); }
    if (x.pos) { c.pos = x.pos; c.cw = x.cw.map(function (y) { return pos(c.gv.join(' '), y); }); }
    if (x.sum) c.sum = x.sum;
    c.r = x.r;
    if (x.k) c.k = x.k;
    if (x.w) c.w = x.w;
    if (x.kw) c.kw = x.kw;   /* k = [으뜸, 강한 다른 문장 …, 약한 문장 …] · kw = 강한 다른 문장의 보기 답 */
    if (x.v) c.v = x.v.map(function (y) { var i = y.indexOf(':'); return [y.slice(0, i)].concat(y.slice(i + 1).split('/')); });
    if (x.b1) c.b1 = x.b1;
    c.e = x.e;
    if (x.f) c.f = x.f;
    return { ty: x.ty, a: x.a, j: c };
  }
  var LONG1 = 'For a long time, offices were designed to keep people at their desks.|Managers believed that a worker who walked around was a worker who wasted time.|Yet many good ideas begin in the hallway rather than at the desk.|' +
    'When people from different teams meet by chance, they exchange problems that they would never write in a formal report.|A designer may mention a small trouble, and an engineer may know a simple answer, so a two-minute talk can save a week of work.|' +
    'For this reason, some companies have made their stairs wider and placed their coffee machines in the center of the building.|These changes increase the number of chance meetings.|' +
    'Of course, workers also need quiet rooms, because constant interruption makes it easier to finish difficult work.|The best office is therefore one that offers both a place to focus and a place to meet.';
  var LONG2 = 'People who live alone often say that dinner is the hardest meal of the day.|Cooking for one person seems like a lot of work, so many of them eat quickly in front of a screen.|In one town, a group of neighbors tried to change this with a shared table.|' +
    'Every Wednesday, anyone could bring one dish and sit down with whoever was there.|At first the guests were shy and talked mostly about the food.|After a few weeks, they knew one another\'s names, jobs, and worries.|' +
    'An older man who had fallen ill was visited by people he had met only a month before.|The table did not cost much, but it made the neighborhood feel colder.|Eating together, it turns out, can build ties that last beyond the meal.';

  /* 첫째 벌(과제로 나가는 회차) */
  var P1 = {
    18: { ty: 'R01', a: 2, st: OP.goal, r: 'BBSGDDP', k: [3],
      s: 'Dear Maple Court residents, this is Daniel Reed, the manager of your building.|Many of you have told me that the bicycle room has become too crowded to use.|We looked inside last week and found more than twenty bicycles that nobody seems to ride.|So I am asking every owner to attach a name tag to his or her bicycle by March 20.|Tags are available for free at the front desk.|Any bicycle without a tag after that date will be moved to the storage area.|Thank you for helping us keep the room useful for everyone.',
      o: ['자전거 보관실의 공사 일정을 알리려고', '자전거에 이름표를 달아 달라고 요청하려고', '새 자전거 보관실의 위치를 안내하려고', '타지 않는 자전거의 기부를 부탁하려고', '자전거 보관실 이용 요금 인상을 알리려고'],
      w: 'I am asking every owner 뒤에 부탁하는 일이 바로 나와요.', v: ['crowded:붐비는/어두운/잠긴', 'attach:붙이다/떼어 내다/빌려주다', 'available:구할 수 있는/값비싼/금지된'],
      e: '3월 20일까지 자전거에 이름표를 달아 달라고 부탁하는 글이에요.' },
    19: { ty: 'R02', a: 3, st: '다음 글에 드러난 Mina의 심경 변화로 가장 적절한 것은?', r: 'SSSTSSS', k: [3, 4],
      s: 'Mina stood behind the curtain and held her violin tightly.|Her hands were cold, and her heart was beating so fast that she could hear it.|"What if I forget the second part?" she whispered to herself.|Then the lights came up, and she saw her grandmother smiling in the front row.|Mina took a slow breath and played the first note, and it rang out clear and warm.|With every line, her fingers moved more freely.|When the last note ended and the hall filled with applause, she could not stop smiling.',
      o: ['bored → surprised', 'angry → calm', 'nervous → delighted', 'proud → ashamed', 'excited → disappointed'],
      w: 'Then 뒤로 할머니의 미소를 보고 마음이 풀리기 시작해요.', v: ['tightly:꽉/살짝/천천히', 'whispered:속삭였다/소리쳤다/물려주었다', 'applause:박수/침묵/연기'],
      e: '무대 뒤에서는 떨었지만 연주를 마치고는 기뻐서 웃음이 멈추지 않았어요.' },
    20: { ty: 'R03', a: 5, st: OP.claim, r: 'NNTEGYC', k: [4, 6, 2],
      s: 'Many students plan every minute of their day before it begins.|A full plan looks responsible, and it may feel good to write one.|However, a day without any empty space breaks as soon as one thing goes wrong.|A late bus or a difficult problem can push everything else off the page.|You should leave some time in your plan with nothing in it.|That empty hour can absorb a delay, and if nothing goes wrong, it becomes a time to rest.|A good plan is one that can bend without breaking.',
      o: ['하루 계획은 전날 밤에 세워야 한다.', '어려운 일부터 먼저 끝내야 한다.', '계획을 친구와 함께 점검해야 한다.', '쉬는 시간에는 공부를 떠올리지 말아야 한다.', '계획에 비어 있는 시간을 남겨 두어야 한다.'],
      w: 'You should 뒤에 글쓴이가 하라고 하는 일이 나와요.', kw: ['계획은 휘어도 부러지지 않아야 한다고 같은 뜻을 다시 말해요.'], v: ['absorb:흡수하다/늘리다/감추다', 'delay:늦어짐/약속/규칙', 'bend:휘다/부러지다/자라다'],
      e: '일이 어긋나도 버틸 수 있게 계획에 빈 시간을 남겨 두라는 글이에요.' },
    21: { ty: 'R04', a: 4, st: '밑줄 친 open the kitchen door가 다음 글에서 의미하는 바로 가장 적절한 것은?', r: 'BEDDSSG', k: [6, 4], ul: [5, 'open the kitchen door'],
      s: 'When people learn something new, they often hide the messy part of the process.|They show the finished painting but not the ten bad ones under the bed.|As a result, beginners believe that others succeed on the first try.|They compare their own rough work with someone else\'s best work and give up early.|A teacher I know does the opposite and pins her failed drafts to the classroom wall.|"I open the kitchen door, not just the dining room," she says.|By showing how many mistakes come before a good result, she helps her students keep going.',
      o: ['invite students to cook together', 'choose the best work for an exhibition', 'hide mistakes so that students feel safe', 'reveal the imperfect process behind a result', 'give students more time to finish'],
      w: 'By showing 뒤에서 밑줄 친 말을 쉬운 말로 풀어 줘요.', kw: ['pins her failed drafts 로 서툰 과정을 보여 주는 일을 말해요.'], v: ['messy:어수선한/비싼/조용한', 'opposite:반대되는 것/같은 것/마지막 것', 'drafts:초안/상장/규칙'],
      e: '부엌은 결과가 나오기 전의 서툰 과정이에요. 그 과정을 그대로 보여 준다는 뜻이에요.' },
    22: { ty: 'R05', a: 4, st: OP.gist, r: 'NTYEGEF', k: [4, 1, 2],
      s: 'Museums often ask visitors to be quiet, as if silence were the best way to respect art.|But a painting that no one talks about soon becomes only a picture on a wall.|When two people describe what they see, each of them notices something the other missed.|One may point to a small shadow, and the other may wonder why a figure is looking away.|Talking about a work with others helps us understand it more deeply.|Some museums have started tours in which the guide asks questions and says very little.|Visitors on these tours stay longer in front of each painting and remember more of it.',
      o: ['미술관에서는 조용히 해야 작품에 집중할 수 있다.', '미술 작품은 여러 번 볼수록 새롭게 보인다.', '안내자의 자세한 설명이 감상에 도움이 된다.', '작품에 대해 함께 이야기하면 더 깊이 이해하게 된다.', '유명한 작품일수록 감상하는 시간이 길어진다.'],
      w: '앞뒤의 예시가 모두 이 문장을 뒷받침해요.', kw: ['아무도 말하지 않는 그림은 벽의 그림일 뿐이라고 거꾸로 말해요.'], v: ['silence:침묵/소음/설명', 'notices:알아차린다/잊어버린다/지운다', 'figure:그림 속 인물/액자/가격'],
      e: '작품을 두고 다른 사람과 이야기하면 더 깊이 이해한다는 글이에요.' },
    23: { ty: 'R06', a: 3, st: OP.topic, r: 'GEEECD', k: [4, 0],
      s: 'Trees in a city do much more than make a street look pleasant.|On a hot afternoon, the air under a row of trees can be cooler than the air above bare concrete.|Their leaves catch dust, and their roots take in rainwater that would otherwise flood the road.|People who live near trees also tend to walk more and meet their neighbors more often.|In these ways, city trees support both the health of the environment and the health of the people.|That is why some cities now count their trees as carefully as they count their bridges.',
      o: ['the high cost of planting trees in cities', 'how to choose trees that grow fast', 'the various benefits of trees in the city', 'reasons why city air is getting hotter', 'the history of parks in large cities'],
      w: 'In these ways 로 앞의 예를 모두 묶어요.', kw: ['do much more 로 나무가 주는 것이 많다고 먼저 말해요.'], v: ['pleasant:보기 좋은/위험한/좁은', 'bare:맨 겉이 드러난/젖은/부드러운', 'flood:물에 잠기게 하다/넓히다/청소하다'],
      e: '도시의 나무가 환경과 사람에게 주는 여러 이로움을 말하는 글이에요.' },
    24: { ty: 'R07', a: 1, st: OP.title, r: 'NNTEGEC', k: [4, 6],
      s: 'We usually think of forgetting as a failure of the mind.|When a name slips away, we blame our memory and wish it were stronger.|But imagine a mind that kept every license plate, every price, and every passing face.|It would be so full of details that it could hardly find what mattered.|Forgetting clears away what we no longer need so that important things can stand out.|A gardener does not cut branches because the tree is broken.|In the same way, losing small memories is part of how a healthy mind works.',
      o: ['Forgetting: How the Mind Keeps What Matters', 'Train Your Memory Every Morning', 'Why Gardeners Have Better Memories', 'The Danger of Losing Names and Faces', 'Write It Down Before You Forget'],
      w: '잊는 일이 무엇에 좋은지 글쓴이의 생각을 바로 말해요.', kw: ['In the same way로 정원사 이야기를 묶어 같은 뜻을 다시 말해요.'], v: ['blame:탓하다/칭찬하다/믿다', 'hardly:거의 아니게/언제나/쉽게', 'branches:가지/뿌리/열매'],
      e: '잊는 것은 중요한 것을 남기려고 마음이 하는 일이라는 글이에요.' },
    26: { ty: 'R09', a: 5, st: 'Lena Hartwell에 관한 다음 글의 내용과 일치하지 않는 것은?', r: 'SSSSSSS', k: [5],
      s: 'Lena Hartwell was born in a small fishing town in 1902.|She left school at the age of fourteen to work in her uncle\'s boat shop.|There she learned to draw plans for boats, although no one paid her for the drawings.|In 1931 she opened her own shop and hired six women from the town.|Her light wooden boats became popular with fishermen because they were easy to repair.|She never learned to swim, and she often joked about it.|After she died in 1980, her shop was turned into a small museum.',
      o: ['열네 살에 학교를 그만두었다.', '삼촌의 가게에서 배의 도면 그리는 법을 배웠다.', '1931년에 자신의 가게를 열었다.', '그녀의 배는 수리하기 쉬워 인기가 있었다.', '수영을 잘해서 대회에 나갔다.'],
      w: 'never learned to swim 은 수영을 배운 적이 없다는 말이에요.', v: ['hired:고용했다/가르쳤다/떠나보냈다', 'repair:고치다/팔다/칠하다', 'popular:인기 있는/값싼/드문'],
      e: '수영을 배운 적이 없다고 했으므로 수영 대회에 나갔다는 ⑤가 글과 달라요.' },
    29: { ty: 'R11', a: 4, st: OP.gram, r: 'BYYGD', m: [[0, 'that'], [1, 'difficult'], [2, 'which'], [3, 'stays'], [4, 'gently']],
      s: 'Honey is one of the few foods that can last for years without going bad.|Its low water content makes it difficult for bacteria to grow.|Bees create this condition by fanning their wings, which removes water from the nectar they have collected.|The bottles of honey kept in a cool, dark place stays fresh for a long time.|If the honey becomes solid, you can simply warm it gently until it turns clear again.',
      e: '주어 The bottles 가 복수이므로 stays 를 stay 로 고쳐요.', f: { r: 'stay', x: ['staying', 'has stayed'], p: '주어가 복수인 The bottles 라서', y: ['바로 앞의 place 가 단수라서', '이미 끝난 일을 나타내서'] } },
    30: { ty: 'R12', a: 3, st: OP.word, r: 'BGEDDGC', k: [6, 1], m: [[2, 'useful'], [3, 'valued'], [4, 'common'], [5, 'copy'], [6, 'strengthen']],
      s: 'Small shops cannot always compete with large stores on price.|What they can offer is a closer relationship with their customers.|An owner who remembers what you bought last month can give you more useful advice.|This kind of service makes customers feel valued and gives them a reason to return.|Large stores, on the other hand, serve so many people that personal attention is common.|For this reason, a small shop should not try to copy the methods of a large store.|It should instead strengthen the personal service that only it can give.',
      w: '한 사람씩 챙기는 일은 작은 가게만 할 수 있다고 했어요.', v: ['compete:겨루다/협력하다/빌리다', 'relationship:관계/가격/거리', 'attention:관심/할인/주차'],
      e: '큰 가게는 손님이 너무 많아 한 사람씩 챙기기 어려우므로 common 이 아니라 rare 가 맞아요.' },
    31: { ty: 'R13', a: 2, st: OP.blank, r: 'NTSSSYC', k: [5, 3], b: 6,
      s: 'People often say that creative ideas come from total freedom.|In practice, a blank page with no rules can leave us with nothing to say.|One writing teacher asked two groups to write a short story.|The first group could write about anything, while the second had to include a key, a lost dog, and a rainy night.|The second group finished sooner and wrote stories that surprised even themselves.|The three required items gave them a place to start and a problem to solve.|It seems that ____ can be a friend of creativity rather than its enemy.',
      o: ['silence', 'limits', 'friendship', 'money', 'speed'],
      w: '세 가지를 꼭 넣게 한 일이 어떻게 도움이 되었는지 말해요.', v: ['blank:비어 있는/가득 찬/찢어진', 'include:포함하다/빼다/찾다', 'required:꼭 넣어야 하는/값비싼/잃어버린'],
      e: '정해 준 세 가지가 글을 시작하게 했으므로 제한(limits)이 창의성을 돕는다는 말이에요.' },
    32: { ty: 'R14', a: 5, st: OP.blank, r: 'GEEGPEC', k: [3, 0], b: 6,
      s: 'A map is useful because it leaves things out.|If a map showed every tree, stone, and puddle, it would be as large as the land itself.|No traveler could carry it, and no one could find the road on it.|The mapmaker must decide what the traveler needs and remove the rest.|A good explanation works in the same way.|When we explain an idea to a friend, we do not repeat every detail we know.|We help our listener most when we ____.',
      o: ['speak as quickly as we can', 'list all the facts in the order we learned them', 'use difficult words to sound more certain', 'let the listener explain the idea first', 'choose what matters and drop the rest'],
      w: '설명하는 사람도 The mapmaker 처럼 해야 한다고 했어요.', kw: ['지도가 쓸모 있는 까닭을 leaves things out 으로 말해요.'], v: ['puddle:물웅덩이/다리/울타리', 'remove:없애다/더하다/그리다', 'detail:자세한 내용/큰 줄기/실수'],
      e: '지도처럼 필요한 것만 고르고 나머지는 덜어 내야 듣는 사람에게 도움이 돼요.' },
    35: { ty: 'R15', a: 4, st: OP.odd, r: 'GYEDBDC', k: [0, 6], n5: [1, 2, 3, 4, 5],
      s: 'Group work goes better when each member has a clear role.|When no one knows who is responsible for what, two people may do the same task while another task is forgotten.|A simple list of roles at the first meeting can prevent this problem.|It also makes it easier to ask for help, because everyone knows whom to ask.|Many students prefer to study in a cafe because background noise helps them stay awake.|As the work goes on, the group can change the roles if someone has too much to do.|Clear roles, in short, save time and keep the group fair.',
      w: '모둠에서 맡은 일을 분명히 하자는 글이에요.', v: ['responsible:책임이 있는/게으른/유명한', 'prevent:막다/일으키다/미루다', 'fair:공평한/시끄러운/바쁜'],
      e: '④는 카페에서 공부하는 까닭이라 맡은 일을 분명히 하자는 흐름과 관계가 없어요.' },
    36: { ty: 'R16', a: 2, st: OP.order, r: 'SSSSSS', o: OO, blk: { A: [0, 1], B: [2, 3], C: [4, 5] }, b1: 'B', cl: { A: 'A few weeks later', B: 'the net', C: 'this damage' },
      gv: 'A farmer once complained that the birds were eating his cherries.|He decided to hang a large net over every tree in the orchard.',
      s: 'A few weeks later, however, he found that the leaves were full of holes.|The insects that the birds used to eat had spread to every branch.|At first, the net seemed to work perfectly.|No bird could reach the fruit, and the farmer was proud of his plan.|Seeing this damage, he took down half of the nets.|The birds came back and ate most of the insects, and the trees slowly recovered.',
      w: 'the net 이 주어진 글의 a large net 을 받아요.', v: ['complained:불평했다/자랑했다/약속했다', 'orchard:과수원/시장/창고', 'recovered:회복했다/쓰러졌다/늦어졌다'],
      e: '그물을 친 직후(B), 몇 주 뒤의 피해(A), 피해를 보고 한 일(C)의 차례예요.' },
    38: { ty: 'R17', a: 3, st: OP.ins, r: 'BEDEEG', o: [], pos: [0, 1, 2, 3, 4], cw: ['However', 'the same habit'],
      gv: 'However, the same habit can cause trouble when the facts change.',
      s: 'Our minds like to use shortcuts to save energy.|Once we have decided that a restaurant is good, we do not study its menu again on every visit.|This habit allows us to think about other things while we order.|Suppose that the restaurant has a new cook and the food is no longer good.|We may keep going back for months before we notice the difference.|To avoid this, it helps to look again at our old decisions from time to time.',
      w: 'However 가 앞에 이 습관의 좋은 점이 있어야 한다고 알려 줘요.', v: ['shortcuts:지름길/장애물/설명서', 'allows:할 수 있게 해 준다/막는다/잊게 한다', 'notice:알아차리다/숨기다/바꾸다'],
      e: '습관의 좋은 점(③ 앞)과 사정이 바뀌었을 때의 예(③ 뒤) 사이에 들어가요.' },
    40: { ty: 'R18', a: 1, st: OP.sum, r: 'FFFFFF', k: [4, 2],
      s: 'In one classroom, students were asked to solve puzzles in pairs.|Half of the pairs were told that the puzzles were a test of talent.|The other half were told that the puzzles were a chance to practice.|When a puzzle became hard, the first group tended to stop talking and hide their confusion.|The second group asked each other more questions and tried more ways to solve it.|In the end, the second group solved more of the hard puzzles.',
      sum: 'When a task is described as ____(A) rather than as a measure of talent, people are more likely to ____(B) with each other when it gets hard.',
      o: ['practice …… communicate', 'practice …… compete', 'entertainment …… disagree', 'entertainment …… compete', 'duty …… communicate'],
      w: 'The second group 이 어려울 때 무엇을 더 했는지 말해요.', kw: ['a chance to practice 가 요약문 (A)의 짝이에요.'], v: ['talent:재능/노력/성격', 'tended:경향이 있었다/거절했다/끝냈다', 'confusion:혼란/기쁨/해답'],
      e: '연습(practice)이라고 들은 학생들이 어려울 때 서로 더 묻고 말했으므로(communicate) ①이에요.' },
    41: { ty: 'R19', a: 2, st: OP.title2, r: 'NNTYEEDDC', k: [2, 5, 8], s: LONG1,
      o: ['Quiet Offices Win Every Time', 'Where Ideas Meet: Offices Built for Chance Talks', 'The Rising Price of Office Coffee', 'How Managers Measure Wasted Time', 'Why Formal Reports Still Matter'],
      w: 'Yet 로 옛 생각을 뒤집고 글쓴이의 생각을 말해요.', kw: ['For this reason 뒤에 우연히 만나게 하려고 건물을 바꾼 일이 나와요.', 'therefore 로 글을 묶어 만나는 자리가 있어야 한다고 말해요.'], v: ['hallway:복도/책상/회의실', 'exchange:주고받다/숨기다/그만두다', 'formal:격식을 갖춘/재미있는/짧은'],
      e: '우연한 만남에서 좋은 생각이 나오므로 사무실을 그렇게 짓는다는 글이에요.' },
    42: { ty: 'R20', a: 4, st: OP.word2, r: 'NNTYEEDDC', k: [8, 7], s: LONG1, m: [[3, 'report'], [4, 'save'], [6, 'increase'], [7, 'easier'], [8, 'meet']],
      w: 'The best office 에는 집중할 자리도 있어야 한다고 했어요.', v: ['wasted:낭비했다/아꼈다/나누었다', 'constant:끊임없는/드문/조용한', 'interruption:방해/도움/칭찬'],
      e: '끊임없이 방해를 받으면 어려운 일을 마치기가 더 힘드므로 easier 가 아니라 harder 가 맞아요.' }
  };

  /* 둘째 벌(확인 시험으로 나오는 회차) */
  var P2 = {
    18: { ty: 'R01', a: 3, st: OP.goal, r: 'BBBYGDD', k: [4],
      s: 'Hello, members of the Riverside Reading Club.|This is Grace Moon, and I have been in charge of our Friday meetings for two years.|As you know, we have always met in the small hall of the public library.|The hall will be closed for repairs from May until the end of July.|For this reason, our meetings will be held at the community center during those three months.|The time will stay the same, and the center is only five minutes from the library on foot.|I look forward to seeing you there.',
      o: ['독서 모임의 새 회원을 모집하려고', '도서관 공사에 대한 의견을 구하려고', '모임 장소가 바뀌는 것을 알리려고', '모임 시간을 앞당기자고 제안하려고', '모임을 맡을 사람을 새로 뽑으려고'],
      w: '모임을 어디에서 여는지 알리는 문장이에요.', v: ['charge:책임/회비/순서', 'repairs:수리/행사/판매', 'held:열리는/취소되는/미뤄지는'],
      e: '도서관 공사 동안 모임을 주민 센터에서 연다고 알리는 글이에요.' },
    19: { ty: 'R02', a: 2, st: '다음 글에 드러난 Jun의 심경 변화로 가장 적절한 것은?', r: 'SSSTSSS', k: [3, 4],
      s: 'Jun had waited all summer for the day of the mountain trip.|He woke before the alarm, packed his lunch, and ran to the bus stop with a wide smile.|On the bus he counted the tunnels and could hardly sit still.|But as the bus reached the foot of the mountain, dark clouds covered the sky and heavy rain began to fall.|The guide shook his head and said that the path was closed for the day.|Jun looked down at his new boots, which had not touched the trail.|He sat back in his seat and said nothing all the way home.',
      o: ['relieved → worried', 'excited → disappointed', 'jealous → thankful', 'scared → relaxed', 'bored → curious'],
      w: 'But 뒤로 비가 내리면서 기대가 꺾여요.', v: ['packed:챙겼다/버렸다/먹었다', 'covered:뒤덮었다/열었다/지나갔다', 'trail:산길/지붕/정류장'],
      e: '여름 내내 기다린 산행이 비 때문에 막혀 신났다가 실망했어요.' },
    20: { ty: 'R03', a: 4, st: OP.claim, r: 'NNTYGD', k: [4, 2],
      s: 'When a friend tells us about a problem, most of us begin to offer answers at once.|We want to be helpful, and a quick answer feels like help.|But a person in trouble often needs to be heard before being advised.|An early answer can even make the person feel that the problem was small.|So before you give advice, ask a question and listen to the whole story.|You may find that your friend reaches the answer alone while speaking.',
      o: ['친구의 문제는 어른에게 알려야 한다.', '조언은 짧고 분명하게 해야 한다.', '친구의 실수는 그 자리에서 알려 주어야 한다.', '조언하기 전에 이야기를 끝까지 들어야 한다.', '고민은 여러 사람에게 말해야 한다.'],
      w: 'So 뒤에 ask 와 listen 으로 할 일을 말해요.', kw: ['But 뒤에 조언보다 들어 주는 일이 먼저라고 말해요.'], v: ['offer:제안하다/거절하다/미루다', 'advised:조언을 받는/칭찬을 받는/꾸중을 듣는', 'whole:전체의/짧은/거짓된'],
      e: '조언하기 전에 먼저 묻고 이야기를 다 들으라는 글이에요.' },
    21: { ty: 'R04', a: 3, st: '밑줄 친 closed the book before the owner could write in it이 다음 글에서 의미하는 바로 가장 적절한 것은?', r: 'SSSSPGC', k: [5, 3], ul: [4, 'closed the book before the owner could write in it'],
      s: 'A company once sold a notebook with a cover that was easy to scratch.|Customers complained, so the designers made a cover that nothing could mark.|To their surprise, the old notebooks continued to sell better.|People said that the scratches made the notebook feel like their own.|A perfect surface, in other words, had closed the book before the owner could write in it.|We grow attached to the things that carry signs of our own use.|Good designers leave a little room for the user to finish the work.',
      o: ['protected the private notes of the owner', 'made the notebook too expensive to buy', 'kept the owner from making the product personal', 'helped the owner write more neatly', 'showed that the designers had listened'],
      w: 'signs of our own use 가 있어야 물건에 정이 든다고 말해요.', kw: ['긁힌 자국 때문에 자기 것처럼 느낀다고 말해요.'], v: ['scratch:긁다/접다/씻다', 'surface:겉면/가격/무게', 'attached:애착을 느끼는/싫증 난/놀란'],
      e: '흠이 안 나는 표지는 주인이 자기 것으로 만들 틈을 막았다는 뜻이에요.' },
    22: { ty: 'R05', a: 5, st: OP.gist, r: 'BNTEGE', k: [4, 2],
      s: 'Some runners check their watches at every turn.|Numbers can be encouraging, and they show progress that we cannot feel.|However, a runner who looks only at numbers may miss what the body is saying.|A dull pain in the knee does not appear on the screen.|Good training depends on listening to your body as well as to your data.|For this reason, coaches often ask runners to leave the watch at home once a week.',
      o: ['달리기 전에 충분히 몸을 풀어야 한다.', '기록을 남기면 운동을 오래 계속할 수 있다.', '무릎이 아플 때는 병원에 가야 한다.', '운동 시간은 조금씩 늘리는 것이 좋다.', '좋은 훈련에는 수치만큼 몸의 신호도 중요하다.'],
      w: '수치와 몸을 함께 말하며 글 전체를 담아요.', kw: ['However 뒤에 숫자만 보면 몸의 말을 놓친다고 해요.'], v: ['progress:나아짐/실수/휴식', 'dull:둔한/즐거운/밝은', 'depends:달려 있다/멈춘다/넘친다'],
      e: '좋은 훈련을 하려면 기록만큼 몸이 보내는 신호도 들어야 한다는 글이에요.' },
    23: { ty: 'R06', a: 1, st: OP.topic, r: 'NGEEYC', k: [5, 1],
      s: 'When we move to a new place, the first friends we make are rarely the people who are most like us.|They are usually the people we happen to see most often.|A neighbor who uses the same elevator has many small chances to say hello.|Someone who sits near us in class slowly becomes a familiar face.|Each short meeting makes the next one easier, and trust grows little by little.|Being near one another, then, plays a large role in how friendships begin.',
      o: ['effects of frequent contact on forming friendships', 'ways to keep in touch with old friends', 'differences between childhood and adult friendships', 'difficulties of living in a small apartment', 'importance of sharing the same hobbies'],
      w: 'then 으로 앞의 예를 묶어 결론을 말해요.', kw: ['처음 사귀는 친구는 자주 마주치는 사람이라고 먼저 말해요.'], v: ['rarely:드물게/언제나/갑자기', 'familiar:낯익은/무서운/바쁜', 'trust:믿음/다툼/비용'],
      e: '자주 마주치는 것이 친구가 되는 데 큰 몫을 한다는 글이에요.' },
    24: { ty: 'R07', a: 4, st: OP.title, r: 'NNTEGDC', k: [4, 6],
      s: 'Most of us believe that a repaired object is worth less than a new one.|A crack in a cup tells us to throw the cup away.|But people who fix their own things often say the opposite.|After you have sewn a button back on, the coat is no longer just something you bought.|The time you spend on a repair becomes part of the object and makes it more precious to you.|You also learn how the thing was made, and you treat it with more care.|What we mend, we keep.',
      o: ['Buy New and Save Your Time', 'How to Choose a Warm Coat', 'The Secret Rules of Cup Design', 'Fix It, and It Becomes Truly Yours', 'Why Old Things Break So Easily'],
      w: '고치는 데 들인 시간이 물건을 소중하게 만든다고 바로 말해요.', kw: ['짧은 한마디로 고친 것은 오래 간직한다고 다시 말해요.'], v: ['repaired:고친/새로 산/잃어버린', 'crack:갈라진 틈/손잡이/무늬', 'precious:소중한/무거운/흔한'],
      e: '직접 고친 물건은 더 소중한 내 것이 된다는 글이에요.' },
    26: { ty: 'R09', a: 3, st: 'Harbor Lane Night Market에 관한 다음 글의 내용과 일치하지 않는 것은?', r: 'BBBBBB', k: [3],
      s: 'The Harbor Lane Night Market opens every Saturday from April to October.|It began in 2009 with only eight food stands near the old harbor.|Today there are more than seventy stands, and about half of them sell handmade goods.|Visitors can enter for free, but they must bring their own cups for drinks.|Live music is played on a small stage until nine o\'clock.|The market does not open in heavy rain, and a notice is posted on its website by noon.',
      o: ['4월부터 10월까지 토요일마다 열린다.', '처음에는 음식 가판대 여덟 개로 시작했다.', '들어가려면 요금을 내야 한다.', '9시까지 라이브 음악이 연주된다.', '비가 많이 오면 열리지 않는다.'],
      w: 'enter for free 는 돈을 내지 않고 들어간다는 말이에요.', v: ['stands:가판대/계단/창문', 'handmade:손으로 만든/수입한/중고의', 'notice:알림글/할인권/음악'],
      e: '무료로 들어갈 수 있다고 했으므로 요금을 낸다는 ③이 글과 달라요.' },
    29: { ty: 'R11', a: 2, st: OP.gram, r: 'BNTGDE', m: [[1, 'older'], [2, 'raising'], [3, 'that'], [4, 'to use'], [5, 'clears']],
      s: 'Many birds travel thousands of kilometers each year to find food and warm weather.|Scientists once believed that young birds simply followed older ones.|But some young birds, raising by people and released alone, still flew in the right direction.|This suggests that part of the map is something they are born with.|They also seem to use the sun and the stars to check their course.|On cloudy nights, when neither can be seen, many birds wait until the sky clears.',
      e: '새들이 사람에게 길러진 것이므로 raising 을 raised 로 고쳐요.', f: { r: 'raised', x: ['raise', 'to raise'], p: '새들이 길러지는 쪽이라 수동의 뜻이라서', y: ['뒤에 목적어가 바로 와서', '문장의 동사가 필요해서'] } },
    30: { ty: 'R12', a: 5, st: OP.word, r: 'BGEEEGC', k: [6, 1], m: [[1, 'helpful'], [2, 'mistakes'], [3, 'compare'], [4, 'awkward'], [5, 'weakens']],
      s: 'Learning a language takes many small steps, and it is easy to miss our own progress.|For this reason, keeping a simple record can be helpful.|Write down one sentence each day, even if it contains mistakes.|After three months, read the first page again and compare it with the latest one.|The early sentences will look short and awkward beside the new ones.|This difference shows how far you have come, and it weakens your will to continue.|A record turns slow growth into something you can see.',
      w: 'A record 가 느린 성장을 눈으로 보게 해 준다고 했어요.', v: ['record:기록/약속/시험', 'latest:가장 최근의/가장 긴/가장 쉬운', 'awkward:어색한/완벽한/재미있는'],
      e: '나아진 것이 보이면 계속할 마음이 커지므로 weakens 가 아니라 strengthens 가 맞아요.' },
    31: { ty: 'R13', a: 3, st: OP.blank, r: 'NNTEEDC', k: [2], b: 6,
      s: 'We tend to trust a person who speaks with confidence.|A firm voice and a steady look make almost any statement sound true.|Yet confidence tells us how sure a speaker feels, not how much the speaker knows.|People who know little about a subject may speak boldly because they cannot see what they are missing.|Experts, on the other hand, often pause and say, "It depends."|Their careful words are sometimes mistaken for weakness.|When we choose whom to believe, then, we should look for ____ rather than for a strong voice.',
      o: ['humor', 'fame', 'knowledge', 'kindness', 'volume'],
      w: 'confidence 가 알려 주는 것과 알려 주지 않는 것을 나눠 말해요.', v: ['confidence:자신감/걱정/거짓말', 'boldly:대담하게/조심스럽게/느리게', 'weakness:약함/친절함/지혜로움'],
      e: '자신 있는 목소리와 아는 것은 다르므로 목소리가 아니라 지식(knowledge)을 보아야 해요.' },
    32: { ty: 'R14', a: 1, st: OP.blank, r: 'BTYGNGC', k: [5, 1], b: 6,
      s: 'Cooks who follow a new recipe often measure every spoon of salt.|Experienced cooks do something different and taste the soup again and again as it boils.|They know that one onion is sweeter than another and that no two stoves give the same heat.|A recipe cannot know these things, but the tongue can.|This does not mean that recipes are useless.|They tell us where to begin, and then the food itself tells us what to do next.|In the kitchen, skill grows when we ____.',
      o: ['check the result and adjust as we go', 'buy the most expensive tools', 'follow each step without any change', 'cook the same dish only once', 'hide our recipes from other cooks'],
      w: 'the food itself 가 무엇을 알려 주는지 말해요.', kw: ['익숙한 요리사는 끓는 동안 자꾸 맛을 본다고 말해요.'], v: ['measure:재다/버리다/섞다', 'experienced:경험이 많은/서두르는/젊은', 'useless:쓸모없는/어려운/비밀스러운'],
      e: '맛을 보며 그때그때 맞춰 가는 요리사 이야기이므로 결과를 살피며 고쳐 간다는 ①이에요.' },
    35: { ty: 'R15', a: 3, st: OP.odd, r: 'GYYBEDC', k: [0, 6], n5: [1, 2, 3, 4, 5],
      s: 'Sleeping in a completely dark room helps the body rest well.|Even a small light from a phone can tell the brain that morning is near.|When the brain receives this signal, it makes less of the hormone that keeps us asleep.|Phone companies release new models every year with larger and clearer screens.|Thick curtains or a simple eye mask can keep light from reaching our eyes.|Moving the phone to another room is an even easier way to protect your sleep.|Darkness, in short, costs nothing and gives us a better night.',
      w: '어두운 방에서 자야 잘 쉰다는 글이에요.', v: ['completely:완전히/가끔/조금', 'signal:신호/소음/꿈', 'protect:지키다/깨우다/줄이다'],
      e: '③은 새 휴대폰 이야기라 어두운 방에서 자자는 흐름과 관계가 없어요.' },
    36: { ty: 'R16', a: 4, st: OP.order, r: 'SSSSSS', o: OO, blk: { A: [0, 1], B: [2, 3], C: [4, 5] }, b1: 'C', cl: { A: 'Their drawings', B: 'the pipe', C: 'the argument' },
      gv: 'Two villages shared one river, and each village blamed the other for the dirty water.',
      s: 'Their drawings were then placed side by side on a long table.|Seen together, the pictures showed a broken pipe that belonged to neither village.|Because the pipe was no one\'s fault, the villagers stopped blaming one another.|They repaired it in a single afternoon and have cleaned the river together ever since.|To end the argument, a young teacher offered a simple plan.|She asked children from both villages to walk along the river and draw what they saw.',
      w: 'the argument 가 주어진 글의 서로 탓하는 일을 받아요.', v: ['argument:다툼/잔치/여행', 'neither:어느 쪽도 아닌/둘 다/한쪽만', 'fault:잘못/자랑/소원'],
      e: '선생님의 제안(C), 아이들의 그림(A), 관을 고친 일(B)의 차례예요.' },
    38: { ty: 'R17', a: 4, st: OP.ins, r: 'BNNGEC', o: [], pos: [0, 1, 2, 3, 4], cw: ['Instead', 'the reason behind the mistake'],
      gv: 'Instead, they slow down and look for the reason behind the mistake.',
      s: 'Everyone makes mistakes, but not everyone learns from them.|Some people feel so embarrassed that they try to forget the mistake at once.|Others correct the answer quickly and move on to the next problem.|People who learn the most do neither of these things.|They ask whether they misread the question, forgot a rule, or hurried too much.|Once they know the cause, they can plan how to avoid the same trouble.',
      w: 'Instead 가 앞에 하지 않는 일이 있어야 한다고 알려 줘요.', v: ['embarrassed:창피한/자랑스러운/지루한', 'misread:잘못 읽었다/외웠다/고쳤다', 'avoid:피하다/만나다/세다'],
      e: '둘 다 하지 않는다는 문장 뒤, 까닭을 묻는 문장 앞인 ④에 들어가요.' },
    40: { ty: 'R18', a: 3, st: OP.sum, r: 'SSSSFF', k: [2, 4],
      s: 'A shop owner put the same cup on two shelves.|On the first shelf, the cup stood alone with its price.|On the second shelf, a short card told who had made the cup and where the clay had come from.|Both cups cost the same, and both were easy to see.|By the end of the month, the second shelf had sold three times as many cups.|Customers often read the card aloud to their friends before they bought one.',
      sum: 'The product became more ____(A) to customers when it was presented with a ____(B) about its origin.',
      o: ['familiar …… discount', 'confusing …… picture', 'attractive …… story', 'expensive …… warning', 'attractive …… question'],
      w: 'a short card 에 무엇이 적혀 있었는지 말해요.', kw: ['three times as many 가 요약문 (A)의 짝이에요.'], v: ['shelf:선반/상자/문', 'clay:점토/유리/종이', 'aloud:소리 내어/몰래/천천히'],
      e: '만든 이야기(story)를 붙인 컵이 더 많이 팔렸으므로 더 끌리게(attractive) 되었다는 ③이에요.' },
    41: { ty: 'R19', a: 1, st: OP.title2, r: 'BBSSSSSGC', k: [8], s: LONG2,
      o: ['One Table, Many New Ties', 'Cook Faster, Eat Healthier', 'The Best Dishes for One Person', 'Why Screens Belong at Dinner', 'How to Open a Small Restaurant'],
      w: 'it turns out 으로 이야기에서 얻은 생각을 묶어요.', v: ['neighbors:이웃들/손님들/친척들', 'worries:걱정거리/요리법/집', 'ties:이어진 정/식탁/규칙'],
      e: '함께 먹는 식탁이 이웃 사이의 정을 만들었다는 글이에요.' },
    42: { ty: 'R20', a: 4, st: OP.word2, r: 'BBSSSSSGC', k: [8, 6], s: LONG2, m: [[2, 'shared'], [4, 'shy'], [6, 'before'], [7, 'colder'], [8, 'build']],
      w: 'it turns out 뒤에 함께 먹으면 생기는 것이 나와요.', v: ['hardest:가장 힘든/가장 맛있는/가장 긴', 'ill:아픈/늙은/친한', 'beyond:넘어서/앞에서/없이'],
      e: '아픈 이웃을 찾아갈 만큼 가까워졌으므로 colder 가 아니라 warmer 가 맞아요.' }
  };

  /* 셋째 벌(새 지문 시험지 lec_omr_new 로만 나오는 회차 · 빈칸과 함축 의미 열 문항 · 정답 묶음 목록과 확인 시험에는 안 나옴) */
  var P3 = [
    { yy: 2023, mm: 3, no: 21, ty: 'R04', a: 5, st: '밑줄 친 watering the leaves instead of the roots가 다음 글에서 의미하는 바로 가장 적절한 것은?', r: 'NEETSDG', k: [6, 1], ul: [4, 'watering the leaves instead of the roots'],
      s: 'When a team is doing badly, its leaders often begin with what everyone can see.|They order new uniforms, repaint the office, or hang a fresh slogan on the wall.|For a week or two the place looks different, and hope returns.|Soon, however, the same arguments and the same delays come back.|One coach I met called this watering the leaves instead of the roots.|She spent her first month asking the players how they made decisions and why they had stopped trusting one another.|A team changes only when someone deals with the causes that lie below the surface.',
      o: ['asking too many questions before a decision', 'giving each player a different job', 'hiring a new leader every season', 'solving the smallest problems first', 'changing the look while ignoring the causes'],
      w: 'the causes 를 다뤄야 팀이 바뀐다고 말해요.', kw: ['new uniforms 처럼 눈에 보이는 것만 바꾸는 일을 말해요.'], v: ['arguments:말다툼/응원/연습', 'delays:늦어짐/승리/규칙', 'surface:겉/바닥/가운데'],
      e: '겉모습만 바꾸고 문제의 까닭은 그대로 둔다는 뜻이에요.' },
    { yy: 2023, mm: 6, no: 21, ty: 'R04', a: 1, st: '밑줄 친 leave the last page blank가 다음 글에서 의미하는 바로 가장 적절한 것은?', r: 'BBSEEG', k: [5, 3], ul: [2, 'leave the last page blank'],
      s: 'Some teachers end every lesson with a perfect summary.|The students copy it down, close their notebooks, and feel that the topic is finished.|My history teacher did something else and liked to leave the last page blank.|He would stop at the most interesting point and ask what might have happened next.|On the bus home we argued about it, and some of us went to the library to look for an answer.|Because he did not finish the story for us, we kept thinking long after the bell.',
      o: ['let students continue the thinking themselves', 'give students more time to copy the notes', 'skip the final chapter of the textbook', 'make the history test easier for everyone', 'hide the mistakes that students have made'],
      w: 'Because he did not finish 뒤에서 생각이 이어진 까닭을 말해요.', kw: ['the most interesting point 에서 멈추고 물었다고 풀어 줘요.'], v: ['summary:요약/숙제/시험', 'copy:베껴 쓰다/지우다/읽어 주다', 'argued:의견을 다투었다/잠들었다/노래했다'],
      e: '이야기를 다 끝내 주지 않아서 학생들이 스스로 계속 생각하게 했다는 뜻이에요.' },
    { yy: 2022, mm: 6, no: 21, ty: 'R04', a: 3, st: '밑줄 친 a door with the handle only on the inside가 다음 글에서 의미하는 바로 가장 적절한 것은?', r: 'BBBTSDG', k: [6, 5], ul: [4, 'a door with the handle only on the inside'],
      s: 'Many shy people believe that others do not want to talk to them.|They sit at the end of the table, look at their phones, and wait for someone to speak first.|When nobody does, the silence seems to prove that they were right.|What they fail to see is that the people around them are waiting too.|A friend of mine said that shyness is a door with the handle only on the inside.|No one else can turn it, however kind they may be.|A simple question from the shy person is often enough to start a warm conversation.',
      o: ['a problem that other people create', 'a habit that disappears with age', 'a barrier that only the shy person can open', 'a wall that protects us from rude people', 'a sign that others are not interested in us'],
      w: 'the shy person 이 먼저 말을 걸면 된다고 풀어 줘요.', kw: ['No one else 로 다른 사람은 열어 줄 수 없다고 말해요.'], v: ['silence:침묵/소음/박수', 'prove:증명하다/숨기다/바꾸다', 'handle:손잡이/자물쇠/창문'],
      e: '수줍음은 다른 사람이 아니라 그 사람만 먼저 열 수 있는 벽이라는 뜻이에요.' },
    { yy: 2022, mm: 3, no: 21, ty: 'R04', a: 2, st: '밑줄 친 borrow the bones, not the face가 다음 글에서 의미하는 바로 가장 적절한 것은?', r: 'BBSSEEG', k: [6, 4], ul: [3, 'borrow the bones, not the face'],
      s: 'Young writers are often told to be completely original.|Afraid of copying, they stare at an empty screen and write nothing.|An old novelist gave me kinder advice about the books I loved.|She told me to borrow the bones, not the face.|I took apart my favorite story and studied how it opened, where it slowed down, and when the secret came out.|Then I used that order to tell a story about my own grandmother.|Learning the structure of a good work, and filling it with our own life, is how most writers begin.',
      o: ['copy a story word for word to improve it', 'learn the structure but tell your own story', 'write about people you have never met', 'describe characters without naming them', 'choose short books over long ones'],
      w: 'the structure 와 our own life 로 뼈와 얼굴을 나눠 말해요.', kw: ['how it opened 부터 이야기의 짜임을 살핀 일을 말해요.'], v: ['original:독창적인/오래된/정확한', 'stare:빤히 보다/두드리다/끄다', 'structure:짜임/제목/결말'],
      e: '좋은 글의 짜임은 배우되 내용은 자기 이야기로 채우라는 뜻이에요.' },
    { yy: 2023, mm: 3, no: 31, ty: 'R13', a: 3, st: OP.blank, r: 'SSDDTGC', k: [5, 3], b: 6,
      s: 'Put a bowl of fruit on the table and a box of cookies on the highest shelf.|Within a week, most families eat more fruit and fewer cookies.|No one has given a speech about health, and no rule has been made.|What has changed is only what the family sees when they walk into the kitchen.|We like to think that we choose our food with our reason.|In fact, we usually reach for whatever our eyes meet first.|If you want to build a good habit, then, make it ____.',
      o: ['secret', 'expensive', 'visible', 'difficult', 'social'],
      w: 'whatever our eyes meet first 로 눈에 띄는 것을 고른다고 말해요.', kw: ['달라진 것은 가족의 눈에 보이는 것뿐이라고 말해요.'], v: ['shelf:선반/냉장고/바닥', 'speech:연설/벌/선물', 'reason:이성/습관/입맛'],
      e: '먼저 눈에 띄는 것에 손이 가므로 좋은 습관은 눈에 보이게(visible) 두라는 말이에요.' },
    { yy: 2023, mm: 6, no: 31, ty: 'R13', a: 1, st: OP.blank, r: 'BBTEEGC', k: [5, 2], b: 6,
      s: 'Parents today work hard to fill every hour of a child\'s vacation.|There are camps, lessons, and screens for every empty afternoon.|Yet many artists remember long summers when nothing was planned.|With no toys in reach, one of them built a small theater out of boxes.|Another invented a language because there was no one to talk to.|An empty hour pushes the mind to make something of its own.|We should not be too quick to save our children from ____.',
      o: ['boredom', 'danger', 'failure', 'noise', 'homework'],
      w: 'An empty hour 가 마음에 무엇을 하게 하는지 말해요.', kw: ['Yet 뒤에 아무 계획이 없던 긴 여름을 떠올린다고 말해요.'], v: ['vacation:방학/생일/학기', 'empty:비어 있는/즐거운/바쁜', 'invented:만들어 냈다/배웠다/잊었다'],
      e: '빈 시간이 무언가를 만들게 하므로 심심함(boredom)을 서둘러 없애지 말라는 글이에요.' },
    { yy: 2022, mm: 6, no: 31, ty: 'R13', a: 4, st: OP.blank, r: 'BBSSDDC', k: [3, 0], b: 6,
      s: 'A meeting that ends quickly with every head nodding looks like a success.|The members smile, shake hands, and go back to work.|A month later, someone quietly admits that she saw the problem from the beginning.|She had said nothing because no one else seemed worried.|Careful leaders therefore ask each person to name one weak point before the vote.|The question feels uncomfortable, but it brings hidden doubts into the light.|Easy ____, it turns out, can be more dangerous than a loud debate.',
      o: ['money', 'laughter', 'training', 'agreement', 'victory'],
      w: 'no one else seemed worried 때문에 말하지 않았다고 해요.', kw: ['every head nodding 이 빈칸에 들어갈 말과 같은 모습이에요.'], v: ['admits:인정하다/거절하다/묻다', 'doubts:의심/칭찬/약속', 'debate:토론/잔치/공연'],
      e: '모두 고개를 끄덕인 회의가 문제를 덮었으므로 쉬운 동의(agreement)가 위험하다는 말이에요.' },
    { yy: 2023, mm: 3, no: 33, ty: 'R14', a: 4, st: OP.blank, r: 'BBTDGDC', k: [4, 3], b: 6,
      s: 'When a river is straightened, the water runs faster and boats can travel more easily.|For this reason, engineers once removed the curves from many rivers.|They did not expect what came next.|The fast water cut deep into the banks and flooded the towns downstream.|The curves had not been a mistake, for they slowed the water and spread it over the fields.|Some of these rivers are now being given back their bends at great cost.|Before we remove something that looks useless, we should ____.',
      o: ['wait until it breaks by itself', 'replace it with something faster', 'ask other towns to pay for it', 'find out what work it has been doing', 'measure how much space it takes'],
      w: 'they slowed the water 로 굽은 곳이 하던 일을 말해요.', v: ['curves:굽은 곳/다리/물고기', 'banks:강둑/폭포/배', 'useless:쓸모없는/비싼/위험한'],
      e: '쓸모없어 보인 굽은 곳이 물을 늦추고 있었으므로 없애기 전에 하던 일부터 알아보라는 말이에요.' },
    { yy: 2023, mm: 6, no: 34, ty: 'R14', a: 2, st: OP.blank, r: 'SSSDDGC', k: [5, 3, 4], b: 6,
      s: 'Two hikers walked the same path on the same morning.|One of them wanted to reach the top before noon and looked at his watch at every turn.|The other carried a small notebook and drew the plants that she did not know.|When they met at the top, he could describe only the time it had taken.|She could describe a blue flower, a broken bridge, and the smell of wet stone.|What we remember of a journey depends on where our attention went along the way.|The path was the same, but ____.',
      o: ['neither of them had reached the top', 'each of them had walked through a different one', 'the weather had changed before noon', 'the plants had already disappeared', 'he had carried a much heavier bag'],
      w: 'where our attention went 에 따라 기억이 달라진다고 말해요.', v: ['describe:묘사하다/그만두다/빌리다', 'journey:여정/지도/신발', 'attention:주의/걸음/약속'],
      e: '길은 같아도 눈길을 둔 곳이 달라 서로 다른 길을 걸은 셈이라는 말이에요.' },
    { yy: 2022, mm: 6, no: 32, ty: 'R14', a: 5, st: OP.blank, r: 'BTDDDGC', k: [5, 4], b: 6,
      s: 'People often thank a guide dog for knowing the way.|The dog, however, does not know where its owner wants to go.|The owner holds the map in mind and decides when to turn.|The dog watches for cars, steps, and low branches, and it stops when the road is not safe.|If either of them tried to do both jobs, the walk would end badly.|The pair moves well because each one trusts the other with a different task.|Good partners, in the same way, do not need to ____.',
      o: ['be polite to each other', 'meet each other every day', 'choose a leader by voting', 'learn from their mistakes', 'have the same skills'],
      w: 'a different task 로 서로 다른 일을 맡는다고 말해요.', kw: ['either of them 뒤에 한쪽이 둘 다 하면 안 된다고 말해요.'], v: ['branches:나뭇가지/자동차/신호등', 'trusts:믿고 맡기다/따라 하다/피하다', 'task:맡은 일/이름/길'],
      e: '서로 다른 일을 맡아 믿고 맡기는 짝이므로 같은 능력을 갖출 까닭은 없다는 말이에요.' }
  ];

  /* ================================================================ 회차 · 정답 묶음 */
  var LA = [3, 1, 5, 2, 4, 1, 3, 5, 2, 4, 3, 1, 2, 5, 4, 2, 3];   /* 연습 듣기의 정답(class-mock.js LI_ANS 와 같음) */
  var TYS = ['R01', 'R02', 'R03', 'R04', 'R05', 'R06', 'R07', 'R08', 'R09', 'R10', 'R10', 'R11', 'R12', 'R13', 'R14', 'R14', 'R14', 'R15', 'R16', 'R16', 'R17', 'R17', 'R18', 'R19', 'R20', 'R21', 'R22', 'R23'];
  var REST = { 25: 4, 27: 2, 28: 5, 33: 3, 34: 1, 37: 5, 39: 2, 43: 4, 44: 2, 45: 5 };   /* 카드가 없는 번호 */
  var THREE = [6, 13, 15, 21, 29, 33, 34, 37, 39, 42];
  /* 다시 풀 때 묻는 것(첫 벌만): kn 뜻을 묻는 문장 · km [바른 뜻, 틀린 뜻, 구문 이름, 틀린 뜻, 이름, 기본 이름] · kv [[어휘, 바른 뜻, 틀린 뜻, 꼬리표, 틀린 뜻, 꼬리표] …] · ol 보기 다섯의 이름(0 = 정답) · fs 어법의 구문 이름 */
  var WY1 = {
    18: { kn: 3, km: ['그래서 모든 주인에게 3월 20일까지 자전거에 이름표를 붙여 달라고 부탁드립니다.', '그래서 모든 주인이 3월 20일까지 자전거에 이름표를 붙였는지 여쭙고 있습니다.', 2, '그래서 제가 3월 20일까지 모든 주인의 자전거에 이름표를 붙이겠다고 알립니다.', 1, 2],
      kv: [['attach', '붙이다', '떼어 내다', '', '빌려주다', ''], ['owner', '주인', '손님', '', '관리인', '']], ol: [4, 0, 1, 2, 4] },
    19: { kn: 3, km: ['그때 조명이 켜졌고, 그녀는 앞줄에서 웃고 있는 할머니를 보았다.', '그때 조명이 켜졌고, 할머니는 앞줄에서 웃고 있는 그녀를 보았다.', 1, '그때 조명이 켜졌고, 그녀는 앞줄에 앉은 할머니를 보며 웃었다.', 3, 3],
      kv: [['lights', '조명', '커튼', '', '음악', ''], ['front row', '앞줄', '뒷줄', '', '무대 옆', '']], ol: [4, 4, 0, 3, 3] },
    20: { kn: 4, km: ['계획 안에 아무것도 넣지 않은 시간을 얼마쯤 남겨 두어야 한다.', '계획에 아무것도 없다면 얼마쯤 시간을 들여 그것을 채워야 한다.', 4, '아무것도 들어 있지 않은 계획은 얼마 동안 그대로 두어야 한다.', 3, 3],
      kv: [['leave', '남겨 두다', '떠나다', '*', '빌리다', ''], ['nothing', '아무것도 없음', '무엇이든', '', '한 가지', '']], ol: [1, 1, 4, 4, 0] },
    21: { kn: 6, km: ['좋은 결과 앞에 실수가 얼마나 많은지 보여 주어 그녀는 학생들이 계속하도록 돕는다.', '학생들이 계속하도록 도와서 그녀는 좋은 결과 앞에 실수가 얼마나 많은지 보여 준다.', 3, '학생들이 실수를 얼마나 많이 하는지 보여 주어 그녀는 좋은 결과가 나오도록 돕는다.', 2, 3],
      kv: [['result', '결과', '까닭', '', '과정', ''], ['mistakes', '실수', '연습', '', '규칙', '']], ol: [1, 3, 3, 0, 4] },
    22: { kn: 4, km: ['다른 사람들과 작품에 대해 이야기하면 그것을 더 깊이 이해하게 된다.', '다른 사람들과 함께 작품을 만들면 더 깊이 이해한 것을 이야기하게 된다.', 1, '작품에 대해 이야기하면 다른 사람들이 우리를 더 깊이 이해하게 된다.', 2, 1],
      kv: [['work', '작품', '일', '*', '일터', ''], ['deeply', '깊이', '빠르게', '', '조용히', '']], ol: [3, 4, 3, 0, 1] },
    23: { kn: 4, km: ['이렇게 도시의 나무는 환경의 건강과 사람들의 건강을 모두 떠받친다.', '이렇게 도시의 나무는 환경과 사람들의 건강이 떠받쳐 주어야 자란다.', 1, '이렇게 도시의 나무는 사람들의 건강을 위해 환경의 건강을 떠받친다.', 4, 1],
      kv: [['support', '떠받치다', '막다', '', '발표하다', ''], ['environment', '환경', '정부', 'government', '설비', 'equipment']], ol: [4, 4, 0, 3, 1] },
    24: { kn: 4, km: ['잊는 일은 더는 필요 없는 것을 치워서 중요한 것이 눈에 띄게 한다.', '잊는 일은 중요한 것이 눈에 띄지 않아서 그것을 필요 없게 한다.', 4, '우리는 필요 없는 것을 치우는 일을 잊어서 중요한 것만 눈에 띈다.', 1, 4],
      kv: [['clears away', '치우다', '채우다', '', '기억하다', ''], ['stand out', '눈에 띄다', '사라지다', '', '참고 견디다', '']], ol: [0, 1, 1, 3, 4] },
    26: { kn: 5, km: ['그녀는 수영을 배운 적이 없었고, 그것을 두고 자주 농담을 했다.', '그녀는 수영을 배우고 나서, 배우던 때를 두고 자주 농담을 했다.', 4, '그녀는 수영을 배운 적이 없는 사람들을 두고 자주 농담을 했다.', 3, 4],
      kv: [['joked', '농담하다', '화내다', '', '걱정하다', ''], ['never', '한 번도 ~ 않다', '자주', '', '거의 다', '']] },
    29: { fs: 1 },
    30: { kn: 6, km: ['그 대신 그 가게만이 줄 수 있는 개인적인 서비스를 강화해야 한다.', '그 대신 개인적인 서비스만이 그 가게를 더 강하게 만들 수 있다.', 1, '그 대신 개인적인 서비스를 강화하는 일은 그 가게만이 할 수 있다.', 3, 3],
      kv: [['strengthen', '강화하다', '줄이다', '', '길게 하다', 'lengthen'], ['instead', '그 대신', '게다가', '', '그러므로', '']] },
    31: { kn: 5, km: ['꼭 넣어야 하는 세 항목이 그들에게 시작할 자리와 풀 문제를 주었다.', '그들은 시작할 자리와 풀 문제를 찾으려고 세 항목을 꼭 넣어야 했다.', 1, '세 항목을 꼭 넣게 하자 그들은 시작한 자리에서 문제를 풀어 주었다.', 2, 1],
      kv: [['required', '꼭 넣어야 하는', '값비싼', '', '잃어버린', ''], ['items', '항목', '글자', '', '규칙', '']], ol: [4, 0, 1, 4, 2] },
    32: { kn: 3, km: ['지도를 만드는 사람은 여행자에게 필요한 것을 정하고 나머지를 없애야 한다.', '여행자는 지도를 만드는 사람에게 필요한 것을 정하고 나머지를 없애야 한다.', 1, '지도를 만드는 사람은 여행자가 나머지를 없애야 하는지를 정해 주어야 한다.', 2, 2],
      kv: [['remove', '없애다', '더하다', '', '그리다', ''], ['rest', '나머지', '휴식', '*', '지름길', '']], ol: [4, 3, 4, 1, 0] },
    35: { kn: 0, km: ['구성원마다 맡은 일이 분명할 때 모둠 활동은 더 잘된다.', '모둠 활동이 더 잘될 때 구성원마다 맡은 일이 분명해진다.', 4, '맡은 일이 분명한 구성원이 한 명 있으면 모둠 활동이 더 잘된다.', 3, 4],
      kv: [['role', '맡은 일', '규칙', 'rule', '목표', ''], ['member', '구성원', '기억', 'memory', '번호', 'number']] },
    36: { kn: 2, km: ['처음에는 그 그물이 완벽하게 효과가 있는 것처럼 보였다.', '처음으로 그 그물을 완벽하게 만들어 낸 것처럼 보였다.', 1, '처음에는 그 그물을 완벽하게 만드는 일이 어려워 보였다.', 2, 2],
      kv: [['work', '효과가 있다', '일하다', '*', '걷다', ''], ['net', '그물', '둥지', 'nest', '지붕', '']] },
    38: { kn: -1, km: ['하지만 사실이 바뀌면 같은 습관이 문제를 일으킬 수 있다.', '하지만 문제가 생기면 같은 습관이 사실을 바꿀 수 있다.', 4, '하지만 같은 습관이 사실을 바꾸어 문제를 일으킬 수 있다.', 1, 4],
      kv: [['cause', '일으키다', '막다', '', '고치다', ''], ['habit', '습관', '서식지', 'habitat', '재능', '']] },
    40: { kn: 4, km: ['둘째 모둠은 서로 더 많이 묻고 그것을 풀 방법을 더 많이 시도했다.', '둘째 모둠은 서로 더 많이 묻는 것이 그것을 푸는 방법임을 알았다.', 2, '둘째 모둠은 더 많이 물어 온 다른 모둠을 도와 그것을 풀려고 했다.', 1, 2],
      kv: [['each other', '서로', '저마다 따로', '', '선생님께', ''], ['tried', '시도하다', '피하다', '', '지친', 'tired']], ol: [0, 2, 4, 4, 2] },
    41: { kn: 2, km: ['하지만 좋은 생각은 책상에서보다 복도에서 시작되는 일이 많다.', '하지만 좋은 생각은 복도에서보다 책상에서 시작되는 일이 많다.', 4, '하지만 좋은 생각이 많으면 책상에서 일어나 복도로 나가게 된다.', 1, 4],
      kv: [['hallway', '복도', '책상', '', '회의실', ''], ['rather than', '~보다는', '~와 함께', '', '~ 때문에', '']], ol: [3, 0, 1, 1, 4] },
    42: { kn: 8, km: ['그러므로 가장 좋은 사무실은 집중할 곳과 만날 곳을 모두 주는 곳이다.', '그러므로 가장 좋은 사무실은 만나는 곳에서도 집중할 수 있게 해 준다.', 2, '그러므로 사무실은 집중할 곳과 만날 곳 가운데 가장 좋은 한 곳을 준다.', 1, 3],
      kv: [['offers', '내어 주다', '빼앗다', '', '바라다', ''], ['focus', '집중하다', '쉬다', '', '모이다', '']] }
  };
  /* 어휘 뜻 «기본꼴|꼴=뜻» · 뜻 앞의 온점 = 셈에 넣지 않음(이름 · 기능어) */
  var GL = {}, GLX = { 18: { march: '3월' }, 20: { leave: '남겨 두다' }, 22: { work: '작품' }, 32: { leave: '빼다', rest: '나머지' }, 36: { work: '효과가 있다' } };
  ('a=.하나의, 어떤;about=.~에 대하여, 약, 대략;above=~ 위에, 위의;absorb=흡수하다, 받아들이다;advice=조언, 충고;after=.~ 후에, ~ 뒤에;afternoon=오후;again=.다시, 또;age=나이, 시대, 나이가 들다;air=공기, 방송하다;allow|allows=허락하다, ~하게 해 주다;also=.또한, ~도;although=.비록 ~이지만;always=.항상, 언제나;am=.~이다, 있다(be의 현재형);' +
    'an=.하나의, 어떤;and=.그리고, ~와;another=.또 하나의, 다른;answer=대답, 답, 대답하다;any=.어떤, 조금도, 누구든;anything=무엇이든, 아무것도;applause=박수갈채;are=.~이다, 있다(be의 현재형);area=지역, 분야, 넓이;around=.~ 주위에, 약, 대략;art=예술, 미술, 기술;as=.~로서, ~할 때, ~처럼;ask|asked|asking|asks=묻다, 부탁하다;at=.~에, ~에서;' +
    'ate=먹었다(eat의 과거);attach=붙이다, 첨부하다;attention=주의, 관심, 집중;available=이용할 수 있는, 구할 수 있는;avoid=피하다, 막다;awake=깨어 있는, 깨다;away=떨어져, 멀리;b=비(알파벳 글자), 둘째 것;back=뒤로, 등, 되돌아;background=배경, 바탕;bacteria=박테리아, 세균;bad=나쁜, 안 좋은;bare=맨살의, 벌거벗은, 텅 빈;be=.~이다, 있다, 되다;' +
    'beating=(심장이) 뛰는, 두드리는;became=되었다(become의 과거);because=.~ 때문에;become|becomes=~이 되다, ~해지다;bed=침대, 바닥;bee|bees=벌;before=.~ 전에, ~ 앞에;beginner|beginners=초보자;begin|begins=시작하다;behind=.~ 뒤에, 뒤처져;believe|believed=믿다, 생각하다;bend=구부리다, 굽다;best=최고의, 가장 잘(good·well의 최상급);' +
    'better=더 나은, 더 잘(good·well의 비교급);bicycle|bicycles=자전거;bird|birds=새;blame=~을 탓하다, 비난, 책임;blank=빈, 빈칸;boat|boats=배, 보트;born=태어난, 타고난;both=.둘 다, 양쪽의;bottle|bottles=병;bought=샀다(buy의 과거);branch|branches=나뭇가지, 분야, 지점;break|breaking|breaks=깨다, 부수다, 휴식;breath=숨, 호흡;' +
    'bridge|bridges=다리, 이어 주다;broken=깨진, 고장 난(break의 분사);building=건물, 짓는 것;bus=버스;but=.그러나, ~을 제외하고;by=.~에 의해, ~ 옆에, ~까지;cafe=카페;came=왔다(come의 과거);can=.~할 수 있다, 깡통;cannot=~할 수 없다;carefully=조심스럽게, 주의 깊게;carry=나르다, 지니다, (out) 수행하다;catch=잡다, (병에) 걸리다;' +
    'cause=원인, 일으키다, 대의;center=중심, 중앙, 센터;chance=기회, 가능성, 우연;change|changes=변화, 바꾸다, 거스름돈;cherry|cherries=체리;city|cities=도시;classroom=교실;clear|clears=분명한, 맑은, 치우다;closer=더 가까운(close의 비교급);coffee=커피;cold=추운, 차가운, 감기;collect|collected=모으다, 수집하다;come=오다, 되다;' +
    'common=흔한, 공통의;company|companies=회사, 함께 있음, 일행;compare=비교하다, 비유하다;compete=경쟁하다;complain|complained=불평하다, 항의하다;concrete=구체적인, 콘크리트;condition=조건, 상태, 길들이다;confusion=혼란, 혼동;constant=끊임없는, 일정한, 상수;content=내용, 콘텐츠, 만족하는;cook=요리하다, 요리사;cool=시원한, 식히다, 멋진;' +
    'cooler=더 서늘한(cool의 비교급);copy=복사본, 베끼다, 복사하다;could=.~할 수 있었다, ~일 수도 있다;count=세다, 중요하다, 계산;course=과정, 강의, 방향;court=.;create=만들다, 창조하다;creative=창의적인;creativity=창의성;crowded=붐비는, 혼잡한;curtain=커튼, 막;customer|customers=고객, 손님;cut=자르다, 줄이다, 베인 상처;damage=손상, 피해, 손상시키다;' +
    'daniel=.;dark=어두운, 어둠;date=날짜, 데이트, 연대를 추정하다;day=날, 하루, 낮;dear=친애하는, 소중한;decide|decided=결정하다, 결심하다;decision|decisions=결정, 판단;deeply=깊이, 몹시;delay=미루다, 지연시키다, 지연;describe|described=묘사하다, 설명하다;designer=디자이너, 설계자;design|designed=설계하다, 디자인, 고안하다;desk|desks=책상;' +
    'detail|details=세부 사항, 상세히 말하다;died=죽었다(die의 과거);difference=차이;different=다른, 다양한;difficult=어려운, 힘든;dining=식사하기, 식사의;do=.하다;does=.하다(do의 3인칭 단수);dog=개;door=문;down=.아래로;draft|drafts=초안, 밑그림;draw|drawings=그리다, 끌어당기다, 이끌어 내다;dust=먼지;each=.각각의, 각자;early=이른, 초기의, 일찍;' +
    'easier=더 쉬운(easy의 비교급);easy=쉬운;eat|eating=먹다;else\'s=다른 사람의;else=그 밖의, 다른;empty=빈, 비우다;end|ended=끝, 끝나다, 목적;enemy=적;energy=에너지, 기운;engineer=기술자, 공학자, 설계하다;environment=환경;even=.심지어, 훨씬, 평평한;every=.모든, ~마다;everyone=모든 사람;everything=모든 것;exchange=교환, 교환하다;' +
    'explain=설명하다;explanation=설명;face=얼굴, 직면하다, 마주하다;fact|facts=사실;failure=실패, ~하지 못함;fail|failed=실패하다, ~하지 못하다;fair=공정한, 상당한, 박람회;fan|fanning=부채질하다, 부채;farmer=농부;fast=빠른, 빨리, 단식하다;feel=느끼다;few=.거의 없는, 적은 수의;figure=수치, 인물, 생각하다;fill|filled=채우다;find=찾다, 발견하다, 알게 되다;' +
    'finger|fingers=손가락;finish|finished=끝내다, 끝나다;first=첫 번째의, 먼저, 처음;fisherman|fishermen=어부;fishing=낚시, 어업;flood=홍수, 물에 잠기다;focus=집중하다, 초점;food|foods=음식, 먹이;for=.~을 위해, ~ 동안, ~ 때문에;forget|forgetting=잊다;forgotten=잊힌(forget의 분사);formal=공식적인, 격식을 차린;' +
    'found=찾았다(find의 과거), 설립하다;fourteen=열넷, 14;free=자유로운, 무료의, 풀어 주다;freedom=자유;freely=자유롭게;fresh=신선한, 새로운;friend=친구;from=.~에서, ~부터;front=앞쪽, 앞의;fruit=과일, 열매;full=가득 찬, 완전한, 배부른;gardener=정원사;gave=주었다(give의 과거);gently=부드럽게, 살며시;get|gets=얻다, 받다, ~하게 되다;give|gives=주다;' +
    'going=가는, ~할 예정인(be going to);good=좋은, 선, 이익;go|goes=가다;grandmother=할머니;group|groups=집단, 무리, 묶다;grow=자라다, 커지다, 재배하다;guide=안내하다, 이끌다, 안내자;habit=습관;had=.가졌다(have의 과거);half=절반, 반의;hall=홀, 넓은 방, 복도;hallway=복도;hand|hands=손, 건네주다;hang=걸다, 매달리다;hard=어려운, 단단한, 열심히;' +
    'hardly=거의 ~ 않다;hartwell=.;has=.가지고 있다(have의 3인칭 단수);have=.가지다, 먹다, ~하게 하다;he=.그는, 그가;health=건강, 보건;healthy=건강한, 건강에 좋은;hear=듣다;heart=심장, 마음, 핵심;held=잡았다, 열렸다(hold의 과거·분사);help|helping|helps=돕다, 도움;her=.그녀의, 그녀를;herself=.그녀 자신, 직접;hide=숨다, 숨기다, 가죽;' +
    'hire|hired=고용하다, 빌리다;his=.그의, 그의 것;hole|holes=구멍;honey=꿀;hot=뜨거운, 더운, 매운;hour=시간, 한 시간;how=.어떻게, 얼마나, ~하는 방법;however=그러나, 아무리 ~해도;i=.나는, 내가;idea|ideas=생각, 아이디어, 개념;if=.만약 ~라면, ~인지 아닌지;imagine=상상하다;important=중요한;in=.~ 안에, ~에서, ~한 상태로;include=포함하다;' +
    'increase=증가하다, 늘리다, 증가;insect|insects=곤충;inside=~ 안에, 안쪽, 내부;instead=대신에;interruption=방해, 중단;into=.~ 안으로, ~로(변화);is=.~이다, ~에 있다;it=.그것;item|items=물품, 항목;its=.그것의;itself=.그 자체, 스스로;joke|joked=농담하다, 농담;just=.그저, 단지, 막, 공정한;keep=유지하다, 계속하다, 지키다;' +
    'kept=유지했다(keep의 과거·분사);key=핵심, 핵심적인, 열쇠;kind=종류, 친절한;kitchen=부엌, 주방;know|knows=알다;land=땅, 육지, 착륙하다;large=큰, 많은;last=마지막의, 지난, 지속되다;late=늦은, 늦게, 후기의;later=나중에, 더 늦은;learn=배우다, 알게 되다;learned=배웠다, 학습된, 학식 있는;leave=떠나다, 남기다, 휴가;leaves=잎들, 떠나다, 남기다;' +
    'left=남은, 왼쪽, 떠났다;lena=.;license=면허, 사용권, 허가하다;light|lights=빛, 가벼운, 불을 붙이다;like=~ 같은, ~처럼, 좋아하다;likely=~할 것 같은, 가능성 있는;line=선, 줄, 줄을 서다;list=목록, 열거하다;listener=듣는 사람, 청자;little=작은, 거의 없는, 거의 ~ 않다;live=살다, 생방송의, 살아 있는;long=긴, 오래, 간절히 바라다;' +
    'longer=더 긴, 더 오래(long의 비교급);look|looked|looking|looks=보다, ~해 보이다, 겉모습;lose|losing=잃다, 지다;lost=잃어버린, 길을 잃은, 잃었다;low=낮은, 낮게, 최저점;machine|machines=기계;made=만들었다, 만들어진(make의 과거·분사);make|makes=만들다, ~하게 하다;manager|managers=관리자, 경영자;many=.많은, 다수;map=지도, 지도로 나타내다;' +
    'maple=.;mapmaker=지도 만드는 사람;march=행진하다, 행진, 3월;matter|mattered=중요하다, 문제, 물질;may=.~일지도 모른다, ~해도 된다, 5월;me=.나를, 나에게;measure=측정하다, 조치, 척도;meet=만나다, 충족시키다;meeting=회의, 만남;meetings=회의들, 만남들;member=구성원, 회원;memory|memories=기억, 기억력, 추억;mention=언급하다, 언급;menu=메뉴, 식단;' +
    'messy=지저분한, 어질러진;method|methods=방법;mina=.;mind|minds=마음, 정신, 꺼리다;minute=분, 잠깐, 아주 작은;miss|missed=놓치다, 그리워하다;mistake|mistakes=실수, 잘못 알다;month|months=달, 개월;more=.더 많은, 더(many·much의 비교급);most=.대부분의, 가장(many·much의 최상급);move|moved=움직이다, 옮기다, 감동시키다;much=.많은, 많이, 훨씬;' +
    'museum|museums=박물관, 미술관;must=.~해야 한다, ~임에 틀림없다;name=이름, 이름을 붙이다;near=.가까운, ~ 가까이, 다가가다;nectar=(꽃의) 꿀, 화밀;need|needs=필요로 하다, ~해야 하다, 필요;neighbor|neighbors=이웃, 이웃하다;net|nets=그물;never=.결코 ~ 않다, 한 번도 ~ 않다;new=새로운;night=밤;no=.하나도 없는, 아니요;nobody=아무도 ~ 않다;' +
    'noise=소음, 소리, 잡음;not=.~않다, 아니다;note=메모, 음, 주목하다, 언급하다;nothing=아무것도 ~않다;notice|notices=알아차리다, 공지;now=지금, 이제;number=수, 숫자, 번호를 매기다;of=.~의, ~ 중에서;off=.떨어져, 벗어나, 꺼진;offer|offers=제공하다, 제안하다, 제안;office|offices=사무실, 직책;often=자주, 흔히;old=오래된, 늙은, 나이가 ~인;' +
    'on=.~ 위에, ~에 관하여, 계속하여;once=한 번, 한때, 일단 ~하면;one|ones=.하나, 한 사람, (앞에 나온) 것;only=.오직, 단지, 유일한;open|opened=열린, 열다, 공개된;opposite=반대의, 반대되는 것, 맞은편의;or=.또는, 그렇지 않으면;orchard=과수원;order=순서, 질서, 주문하다, 명령;other=.다른, 다른 것, 다른 사람;others=.다른 사람들, 다른 것들;' +
    'otherwise=그렇지 않으면, 다르게;our=.우리의;out=.밖으로, 밖에, 나가서;over=.~ 위에, ~ 넘게, ~ 동안, 끝난;own=.자신의, 소유하다;owner=주인, 소유자;page=쪽, 페이지;paid=지불했다(pay의 과거), 유급의;painting=그림, 그림 그리기;pair|pairs=한 쌍, 짝을 짓다;part=부분, 일부, 역할;passing=지나가는, 통과, 건네는;people=사람들, 국민, 민족;' +
    'perfectly=완벽하게, 완전히;personal=개인의, 개인적인;picture=그림, 사진, 상상하다;pin|pins=핀, (핀으로) 꽂다;place|placed=장소, 놓다, 자리;plan|plans=계획, 계획하다;plate=접시, 판;play|played=놀다, 연주하다, (역할을) 하다, 연극;pleasant=즐거운, 쾌적한;point=요점, 점, 가리키다;popular=인기 있는, 대중적인;practice=연습, 관행, 실천하다;' +
    'prefer=더 좋아하다, 선호하다;prevent=막다, 예방하다;price=가격, 값, 값을 매기다;problem|problems=문제;process=과정, 처리하다, 가공하다;proud=자랑스러워하는;puddle=물웅덩이;push=밀다, 몰아붙이다;puzzle|puzzles=수수께끼, 퍼즐, 당황하게 하다;question|questions=질문, 문제, 의문을 갖다;quiet=조용한;rainwater=빗물;rainy=비가 오는;' +
    'rang=울렸다, 전화했다(ring의 과거);rather=오히려, 꽤, 차라리;reach=도달하다, 닿다, (손을) 뻗다;reason=이유, 이성, 추론하다;recover|recovered=회복하다, 되찾다;reed=.;relationship=관계;remember|remembers=기억하다;remove|removes=제거하다, 없애다;repair=수리하다, 수리;repeat=반복하다, 되풀이하다;report=보고하다, 보도하다, 보고서;' +
    'require|required=필요로 하다, 요구하다;resident|residents=주민, 거주자;respect=존중, 존경하다, 측면;responsible=책임이 있는, 책임감 있는;rest=쉬다, 휴식, 나머지;restaurant=식당, 음식점;result=결과, (~의 결과로) 생기다;return=돌아가다, 돌려주다, 반환, 수익;ride=타다, 타고 가기;road=도로, 길;role|roles=역할;room|rooms=방, 공간, 여지;' +
    'root|roots=뿌리, 근원, 뿌리내리다;rough=거친, 울퉁불퉁한, 대강의;row=줄, 열, 노를 젓다;rule|rules=규칙, 지배하다, 통치;same=.같은, 똑같은 것;save=구하다, 절약하다, 저축하다;saw=보았다(see의 과거), 톱;say|says=말하다, 예를 들면;school=학교, (물고기) 떼;second=두 번째의, 초, 둘째로;seem|seemed|seems=~처럼 보이다, ~인 것 같다;' +
    'see|seeing=보다, 알다, 여기다;serve=제공하다, 섬기다, 도움이 되다;service=서비스, 봉사, (배구) 서브;shadow=그림자, 그늘;she=.그녀;shop|shops=가게, 쇼핑하다;short=짧은, 부족한, 키가 작은;shortcut|shortcuts=지름길, 손쉬운 방법;should=.~해야 한다, ~일 것이다;show|showed|showing=보여 주다, 쇼, 프로그램;silence=침묵, 고요;simple=단순한, 간단한;' +
    'simply=단지, 그저, 간단히;six=.여섯;slip|slips=미끄러지다, 쪽지;slow=느린, 늦추다;slowly=천천히;small=작은;smile|smiling=미소, 미소 짓다;so=.그래서, 매우, 그렇게;solid=단단한, 고체, 견고한;solve|solved=해결하다, 풀다;some=.몇몇의, 어떤, 약간의;someone=누군가, 어떤 사람;something=어떤 것, 무언가;soon=곧, 머지않아;sooner=더 일찍(soon의 비교급);' +
    'space=공간, 우주;spread=퍼지다, 퍼뜨리다, 확산;stairs=계단;stand=서다, 참다, 입장;start|started=시작하다, 출발하다, 시작;stay|stays=머무르다, ~인 채로 있다;stone=돌;stood=섰다(stand의 과거·분사);stop=멈추다, 막다, 정류장;storage=저장, 보관;store|stores=저장하다, 가게;story|stories=이야기, (건물의) 층;street=거리, 길;strengthen=강화하다;' +
    'stronger=더 강한(strong의 비교급);student|students=학생;study=연구, 공부하다, 연구하다;succeed=성공하다, 뒤를 잇다;support=지지하다, 지원, 뒷받침하다;suppose=생각하다, 가정하다;surprised=놀란;swim=헤엄치다, 수영;tag|tags=이름표, 꼬리표;take=가져가다, 취하다, (시간이) 걸리다;talent=재능, 인재;talk|talking|talks=말하다, 이야기;task=과제, 일;' +
    'teacher=선생님, 교사;team|teams=팀;ten=.열, 10;tend|tended=~하는 경향이 있다, 돌보다;test=시험, 검사, 시험하다;than=.~보다;thank=감사하다;that=.그, 저것, ~라는 것;the=.그;their=.그들의;them=.그들을, 그것들을;themselves=.그들 자신, 스스로;then=.그때, 그다음에, 그러면;there=.거기에, (there is) ~이 있다;therefore=그러므로;' +
    'these=.이것들, 이;they=.그들, 그것들;thing|things=것, 물건, 일;think=생각하다;this=.이것, 이;three=.셋, 3;tightly=빽빽하게, 단단히;time=시간, 때, 번;to=.~로, ~에게, ~하는 것;told=말했다(tell의 과거·분사);too=.너무, 또한;took=가져갔다, 취했다(take의 과거);total=전체의, 합계, 총 ~이 되다;tour|tours=여행, 견학, 순회하다;town=마을, 소도시;' +
    'traveler=여행자;tree|trees=나무;trouble=곤란, 문제, 괴롭히다;try|tried=노력하다, 시도하다;turned=~으로 바뀌었다, 돌았다;turns=~으로 바뀌다, (~ out) ~으로 밝혀지다;twenty=스물, 20;two-minute=2분짜리;two=.둘, 2;uncle|uncle\'s=삼촌;under=.~ 아래에, ~ 미만의;understand=이해하다;until=.~할 때까지;up=.위로, ~까지;us=.우리를, 우리에게;' +
    'use=사용하다, 사용, 용도;used=사용된, 중고의, ~하곤 했다;useful=유용한;usually=보통, 대개;value|valued=가치, 가치 있게 여기다;very=.매우, 바로 그;violin=바이올린;visit=방문하다, 방문;visitor|visitors=방문객;walk|walked=걷다, 산책시키다, 걷기;wall=벽, 담;warm=따뜻한, 따뜻하게 하다;was=.~이었다, 있었다(be의 과거);waste|wasted=낭비하다, 낭비, 쓰레기;' +
    'water=물, 물을 주다;way|ways=방법, 길, 방식;we=.우리;week|weeks=주, 일주일;were=.~이었다, 있었다(be의 과거);what=.무엇, 무슨, ~하는 것;when=.언제, ~할 때;which=.어느 것, 어떤, ~하는;while=.~하는 동안, ~인 반면에, 잠깐;whisper|whispered=속삭이다;who=.누구, ~하는 사람;whom=.누구를, ~하는 (사람);why=.왜, ~하는 이유;' +
    'wider=더 넓은(wide의 비교급);will=.~할 것이다, 의지, 유언장;wing|wings=날개;wish=바라다, 소망, 소원;with=.~와 함께, ~을 가지고;without=.~ 없이;women=여자들, 여성들(woman의 복수);wonder=궁금해하다, 놀라움, 경이;wooden=나무로 만든;worker|workers=노동자, 일하는 사람;work|works=일하다, 효과가 있다, 일, 작품;would=.~할 것이다, ~하곤 했다;' +
    'write=쓰다, 편지를 쓰다;writing=글쓰기, 글;wrong=틀린, 잘못된, 잘못;wrote=썼다(write의 과거);year|years=해, 년, 나이;yet=.아직, 그렇지만, 이미;you=.너, 당신, 여러분;your=.너의, 당신의').split(';').forEach(function (x) { var i = x.indexOf('='), k = x.slice(0, i); k.split('|').forEach(function (f) { GL['$' + f] = [k, x.slice(i + 1)]; }); });
  function glOf(j, x) {
    var o = {}, f;
    (j.s.concat(j.gv || [], j.sum || []).join(' ').toLowerCase().match(/[a-z]+(?:['-][a-z]+)*/g) || []).forEach(function (w) { var g = GL['$' + w]; if (g) o[g[0]] = g[1]; });
    for (f in x) if (x.hasOwnProperty(f)) o[GL['$' + f][0]] = x[f];
    return o;
  }
  var CARD = [{}, {}], Q = {};
  (function () {
    var n, c, i;
    for (n in P1) if (P1.hasOwnProperty(n)) {
      c = CARD[0][n] = card(P1[n]);
      for (i in WY1[n]) if (WY1[n].hasOwnProperty(i)) c.j[i] = WY1[n][i];
      c.j.gl = glOf(c.j, GLX[n]);
    }
    for (n in P2) if (P2.hasOwnProperty(n)) CARD[1][n] = card(P2[n]);
  }());
  /* SF1: 종이 없는 시험(kd test · 연습). 번호는 띄엄띄엄(듣기 1~6 · 어휘 13~18 · 문법 21~30 · 독해 32~45) · 모두 여기서 새로 지은 글
     칸 = tn 유형 이름 · st 물음 · s 글 · tb 표 · ko 우리말 · sc 듣기 대본 [[말하는 사람, 글] …] · e 해설 · 근거와 뜻과 원인 칸은 없음 */
  var TLONG = ['Jisu wanted to grow tomatoes, but her family lived on the tenth floor.', 'She put three small pots on the balcony and watered them every morning.', 'For a month, nothing happened, and she almost gave up.', 'Then one plant showed a tiny yellow flower.\n',
    'Jisu wrote down how much water and sunlight each pot received.', 'She soon noticed that the pot near the window grew the fastest.', 'She moved the other two pots there and waited again.', 'By August, she had more tomatoes than her family could eat.\n', 'Her notes had helped her ____.', 'She now teaches her neighbors how to start their own balcony gardens.'];
  function tj(ty, a, tn, st, x) { x.tn = tn; x.st = st; if (!x.s) x.s = []; return { ty: ty, a: a, j: x }; }
  function tm5(s, m) { return m.map(function (y) { return [y[0]].concat(pos(s[y[0]], y[1])); }); }
  var TQ = (function () {
    var u1 = ['The little boy was glad to see his old friend at the station.'], u2 = ['The box looked heavy, but it was easy to carry upstairs.'],
      g3 = ['My sister and I like to cook on Sundays.', 'She cut the bread while I washing the apples.', 'We always eat together after everything is ready.'], T = {
      1: tj('L16', 4, '장소', '대화를 듣고, 두 사람이 대화하는 장소로 가장 적절한 곳을 고르시오.', { o: ['서점', '은행', '우체국', '세탁소', '도서관'],
        sc: [['M', 'Hello. How can I help you?'], ['W', 'I would like to have this coat cleaned.'], ['M', 'Sure. It will be ready by Thursday.'], ['W', 'Great. I need it for a trip on Friday.']], e: '코트를 맡기고 찾는 날을 이야기하고 있으므로 두 사람이 있는 곳은 세탁소입니다.' }),
      2: tj('L10', 3, '도표 대화', '표를 보면서 대화를 듣고, 두 사람이 고른 수업을 고르시오.', { tb: { head: ['', 'Class', 'Day', 'Time', 'Price'], rows: [['①', 'Drawing', 'Monday', '4 p.m.', '$20'], ['②', 'Swimming', 'Tuesday', '5 p.m.', '$35'], ['③', 'Photography', 'Wednesday', '5 p.m.', '$25'], ['④', 'Cooking', 'Thursday', '4 p.m.', '$40'], ['⑤', 'Guitar', 'Friday', '6 p.m.', '$25']] },
        sc: [['W', 'I am busy on Mondays and Fridays.'], ['M', 'Then let us start at five o\'clock.'], ['W', 'Good. But I do not want to pay more than thirty dollars.'], ['M', 'There is only one class left, then.']], e: '월요일과 금요일이 아니고, 5시에 시작하며, 30달러를 넘지 않는 수업은 사진 수업입니다.' }),
      3: tj('L11', 2, '응답', '대화를 듣고, 여자의 마지막 말에 대한 남자의 응답으로 가장 적절한 것을 고르시오.', { s: ['Man: ____'], o: ['I bought it at the market.', 'Sure, I will bring it tomorrow.', 'No, it was not raining then.', 'She is taller than my brother.', 'The library closes at six today.'],
        sc: [['W', 'Did you finish the book I lent you?'], ['M', 'Yes, it was really fun.'], ['W', 'Can you give it back this week?']], e: '이번 주에 책을 돌려줄 수 있는지 물었으므로 내일 가져오겠다는 대답이 알맞습니다.' }),
      5: tj('L18', 5, '어색한 대화', '대화를 듣고, 어색한 것을 고르시오.', { sc: [['①', 'M: Where is my pencil? / W: It is under the desk.'], ['②', 'M: How was the movie? / W: It was a little long.'], ['③', 'M: Shall we go for a walk? / W: That sounds nice.'], ['④', 'M: Who made this cake? / W: My father did.'], ['⑤', 'M: When does the bus leave? / W: By the front door.']], e: '버스가 언제 떠나는지 물었는데 장소로 대답한 ⑤가 어색합니다.' }),
      6: tj('L19', 1, '낱말 소리', '다음을 듣고, 첫소리가 나머지와 다른 낱말을 고르시오.', { o: ['city', 'cup', 'cat', 'cold', 'cake'], sc: [['A', 'Listen to the five words.'], ['', 'city, cup, cat, cold, cake']], e: 'city 만 [s] 소리로 시작하고 나머지는 [k] 소리로 시작합니다.' }),
      13: tj('V01', 1, '유의어', '밑줄 친 낱말과 뜻이 가장 가까운 것은?', { s: u1, ul: [0].concat(pos(u1[0], 'glad')), o: ['happy', 'late', 'angry', 'quiet', 'afraid'], e: 'glad 는 «기쁜»이라는 뜻으로 happy 와 뜻이 가깝습니다.' }),
      15: tj('V02', 3, '반의어', '밑줄 친 낱말과 뜻이 반대인 것은?', { s: u2, ul: [0].concat(pos(u2[0], 'heavy')), o: ['large', 'clean', 'light', 'empty', 'strong'], e: 'heavy 는 «무거운», light 는 «가벼운»입니다.' }),
      16: tj('V03', 2, '빈칸', '빈칸에 들어갈 말로 가장 적절한 것은?', { s: ['Please ____ the window. It is getting cold in here.'], o: ['open', 'close', 'break', 'paint', 'clean'], e: '추워지고 있으므로 창문을 닫아 달라는 말이 알맞습니다.' }),
      18: tj('V04', 5, '영영풀이', '다음 뜻에 알맞은 낱말은?', { s: ['a building where people can see old or interesting things'], o: ['market', 'bakery', 'hospital', 'station', 'museum'], e: '오래되거나 재미있는 것을 볼 수 있는 건물은 박물관(museum)입니다.' }),
      21: tj('G01', 4, '영작', '우리말과 뜻이 같도록 빈칸에 들어갈 말로 가장 적절한 것은?', { ko: '나는 저녁을 먹기 전에 숙제를 끝냈다.', s: ['I finished my homework ____ dinner.'], o: ['after I eat', 'I before ate', 'when eating', 'before I ate', 'before ate I'], e: '«~하기 전에»는 before 뒤에 주어와 동사를 씁니다.' }),
      24: tj('G02', 2, '빈칸', '빈칸에 들어갈 말로 가장 적절한 것은?', { s: ['This bridge ____ about fifty years ago.'], o: ['builds', 'was built', 'is building', 'has built', 'was building'], e: '다리는 지어진 것이고 과거의 일이므로 was built 가 알맞습니다.' }),
      27: tj('G03', 3, '어법파악', '밑줄 친 부분 중 어법상 틀린 것은?', { s: g3, m: tm5(g3, [[0, 'like'], [1, 'cut'], [1, 'washing'], [2, 'eat'], [2, 'is']]), f: { r: 'washed' }, e: 'while 뒤에 주어 I 가 있으므로 동사 washed 가 와야 합니다.' }),
      30: tj('G04', 4, '어법파악', '다음 중 어법상 틀린 문장은?', { o: ['There are two cups on the table.', 'He runs faster than his brother.', 'I have known her since last year.', 'She enjoys to read before bed.', 'The letter was written in blue ink.'], e: 'enjoy 뒤에는 동명사가 오므로 enjoys reading 이 맞습니다.' }),
      32: tj('R01', 5, '목적', '다음 글의 목적으로 가장 적절한 것은?', { s: ['Dear students,\n', 'Our school garden needs your help this spring.', 'We are looking for ten people who can water the plants after school.', 'You do not need any experience, because Ms. Lee will show you what to do.', 'If you are interested, please write your name on the list by Friday.\n', 'Thank you.'],
        o: ['정원 공사 일정을 알리려고', '식물 이름을 물어보려고', '봄 소풍 장소를 안내하려고', '새로 온 선생님을 소개하려고', '정원을 돌볼 학생을 모집하려고'], e: '방과 후에 식물에 물을 줄 학생 열 명을 찾는다고 했습니다.' }),
      36: tj('R10', 4, '실용문', '다음 안내문의 내용과 일치하지 않는 것은?', { s: ['Riverside Kite Day'], tb: { head: [], rows: [['Date', 'Saturday, April 12'], ['Time', '10 a.m. to 3 p.m.'], ['Place', 'the grass field next to the Riverside Community Center'], ['Fee', 'free for children under 12, $3 for others'], ['Note', 'Bring your own kite. Drinks are sold at the gate.']] },
        o: ['토요일에 열린다.', '오후 3시에 끝난다.', '잔디밭에서 열린다.', '모두 3달러를 내야 한다.', '연을 가져와야 한다.'], e: '12세 미만 어린이는 무료입니다.' }),
      37: tj('R14', 1, '빈칸 추론', '빈칸에 들어갈 말로 가장 적절한 것은?', { s: ['Many people think that a messy desk is always a bad thing.', 'However, some artists say that seeing many different objects at once gives them new ideas.', 'A shell next to a map may remind them of a trip, and the trip may become a story.', 'For them, a little disorder ____.', 'Of course, they still clean the desk when they need to find something quickly.'], fn: ['disorder 어질러짐'],
        o: ['helps them imagine something new', 'makes them forget their work', 'keeps the room warm in winter', 'shows that they are lazy people', 'costs more than they expected'], e: '여러 물건이 함께 보이면 새로운 생각이 떠오른다고 했으므로 상상을 돕는다는 말이 알맞습니다.' }),
      39: tj('R15', 3, '무관한 문장', '다음 글에서 전체 흐름과 관계 없는 문장은?', { s: ['Walking to school is good for you in many ways.', 'It wakes up your body before the first class.', 'You can also talk with your friends on the way.', 'Buses in the city are usually painted blue or green.', 'After a few weeks, you may feel stronger than before.', 'So why not leave home ten minutes earlier tomorrow?'], n5: [1, 2, 3, 4, 5], o: [], e: '걸어서 학교에 가는 일의 좋은 점을 말하는 글이므로 버스의 색을 말한 문장은 관계가 없습니다.' }),
      40: tj('R16', 2, '글의 순서', '주어진 글 다음에 이어질 글의 순서로 가장 적절한 것은?', { gv: ['One rainy morning, Minho found a wet notebook on a bench near the bus stop.'], s: ['The owner smiled and said that it held two years of drawings.', 'She gave Minho one of them to thank him.', 'There was no name on it, but he saw the name of a small art school inside.', 'He decided to go there after class.', 'At the school, a teacher looked at the notebook and called a student.', 'A few minutes later, the owner ran into the office.'], blk: { A: [0, 1], B: [2, 3], C: [4, 5] }, o: OO.slice(), e: '공책에서 학교 이름을 보고(B), 학교에 찾아가 주인을 만난 뒤(C), 주인이 고마워하는(A) 차례입니다.' }),
      42: tj('R18', 1, '요약문 완성', OP.sum, { s: ['Two groups of children were asked to build the tallest tower they could.', 'The first group heard that only the winner would get a prize.', 'The second group heard that everyone could try as many times as they liked.', 'The first group used the same safe design again and again.', 'The second group tried strange shapes, and some of their towers fell, but the tallest one was theirs.'], sum: 'Children who were allowed to ____(A) freely became more ____(B) in the way they built.',
        o: ['try …… creative', 'rest …… careful', 'win …… nervous', 'copy …… honest', 'talk …… polite'], e: '여러 번 해 볼 수 있던 아이들이 더 새로운 모양을 시도했습니다.' }),
      44: tj('R14', 3, '장문 · 빈칸 추론', '빈칸에 들어갈 말로 가장 적절한 것은?', { s: TLONG.slice(), fn: ['balcony 발코니'], o: ['sell her pots at a good price', 'forget about the first month', 'find what her plants needed', 'move to a house with a yard', 'learn the names of flowers'], e: '물과 햇빛을 적은 덕분에 창가의 화분이 가장 잘 자란다는 것을 알게 되었습니다.' }),
      45: tj('R23', 5, '장문 · 내용 불일치', '윗글의 내용과 일치하지 않는 것은?', { s: TLONG.slice(), fn: ['balcony 발코니'], o: ['지수의 가족은 10층에 살았다.', '화분은 세 개였다.', '노란 꽃이 먼저 피었다.', '화분 두 개를 창가로 옮겼다.', '8월에도 토마토가 열리지 않았다.'], e: '8월에는 가족이 다 먹지 못할 만큼 토마토가 열렸습니다.' }) };
    T[40].a = 3;   /* (B)-(C)-(A) */
    return T;
  }());
  var TNOS = Object.keys(TQ).map(Number).sort(function (a, b) { return a - b; });
  /* 소리 한 개(번호 1~12) · at 시작 · end 답을 고르는 빈 시간이 시작되는 때 */
  var TAU = { id: '0a11d000-0400-4000-8000-000000000021', n: 12, dur: 196, at: [], end: [], ans: [], q: [], x: [], st: 'ok' };
  (function () { var i; for (i = 0; i < 12; i += 1) { TAU.at.push(4 + i * 16); TAU.end.push(12 + i * 16); TAU.ans.push(''); } }());

  var NQ = {};   /* 셋째 벌 {rk: {grade, yy, mm, cs: {번호: 카드}}} */
  P3.forEach(function (x) { var rk = 'g1_' + x.yy + '_0' + x.mm; if (!NQ[rk]) NQ[rk] = { grade: '고1', yy: x.yy, mm: x.mm, cs: {} }; NQ[rk].cs[x.no] = card(x); });
  function kid(n) { return '0a11d000-0100-4000-8000-' + ('000000000000' + n).slice(-12); }
  function oid(n) { return '0a11d000-0200-4000-8000-' + ('000000000000' + n).slice(-12); }
  function range(a, z) { var o = []; for (; a <= z; a += 1) o.push(a); return o; }
  /* 회차 여섯: 앞의 넷 = 첫째 벌(과제로 나감) · 뒤의 둘 = 둘째 벌(아직 안 나간 회차 → 확인 시험이 여기서 나옴) */
  var RD = [[1, '고1', 2026, 10, 0], [2, '고1', 2026, 9, 0], [3, '고1', 2025, 9, 0], [4, '고1', 2024, 9, 0], [5, '고1', 2023, 9, 1], [6, '고1', 2022, 9, 1]];
  function rkOf(g, y, m) { return 'g' + g.charAt(1) + '_' + y + '_' + (m < 10 ? '0' : '') + m; }
  var KEYS = RD.map(function (x) {
    var c = CARD[x[4]], a = LA.map(String), n, rk = rkOf(x[1], x[2], x[3]);
    for (n = 18; n <= 45; n += 1) a.push(String(c[n] ? c[n].a : REST[n]));
    Q[rk] = c;
    return { id: kid(x[0]), kd: 'mock', rk: rk, grade: x[1], yy: x[2], mm: x[3], title: x[2] + '년 ' + x[3] + '월 ' + x[1] + ' 모의고사', no1: 1, n: 45, ans: a,
      ty: range(1, 17).map(function (i) { return 'L' + (i < 10 ? '0' : '') + i; }).concat(TYS), p3: THREE.slice(), mins: 70, by: '', at: x[0] };
  });
  KEYS.push(
    { id: kid(11), kd: 'book', rk: null, grade: null, yy: null, mm: null, title: '빈칸 연습 문제집 1회', no1: 1, n: 20, ans: ['3', '1', '2,4', '5', '2', '4', '*', '1', '3', '5', '2', '2', '4', '1', '5', '3', '1', '4', '-', '-'],
      ty: range(1, 20).map(function (i) { return i <= 18 ? 'R13' : ''; }), p3: [], mins: null, by: 'Joey', at: 11 },
    { id: kid(12), kd: 'own', rk: null, grade: '고2', yy: null, mm: null, title: '구문 확인 자료', no1: 101, n: 10, ans: ['1', '2', '3', '4', '5', '1', '2', '3', '4', ''], ty: range(1, 10).map(function () { return ''; }), p3: [], mins: null, by: 'Dana', at: 12 },
    { id: kid(13), kd: 'own', rk: null, grade: null, yy: null, mm: null, title: '아직 안 쓴 자료', no1: 1, n: 5, ans: ['1', '2', '3', '4', '5'], ty: ['', '', '', '', ''], p3: [], mins: null, by: 'Joey', at: 13 });

  /* SF1: 종이 없는 시험의 열쇠 = 번호 1~45 · 안 나오는 자리는 정답 '-' · 유형 '' */
  var TKEY = { id: kid(21), kd: 'test', rk: 'tm_1', grade: null, yy: null, mm: null, title: '영어능력평가 제1회', no1: 1, n: 45, ans: range(1, 45).map(function (n) { return TQ[n] ? String(TQ[n].a) : '-'; }), ty: range(1, 45).map(function (n) { return TQ[n] ? TQ[n].ty : ''; }), p3: [], mins: null, by: '', at: 0 };
  /* ================================================================ md5(서버의 확인 시험 차례와 같은 셈) */
  function md5(bytes) {
    var K = [], S = [[7, 12, 17, 22], [5, 9, 14, 20], [4, 11, 16, 23], [6, 10, 15, 21]], b = bytes.slice(), n = b.length, h = [0x67452301, 0xefcdab89 | 0, 0x98badcfe | 0, 0x10325476], i, j, a, x, c, d, f, g, t, m, out = '';
    for (i = 0; i < 64; i += 1) K[i] = Math.floor(Math.abs(Math.sin(i + 1)) * 4294967296) | 0;
    b.push(128);
    while (b.length % 64 !== 56) b.push(0);
    for (i = 0; i < 4; i += 1) b.push((n * 8 >>> (8 * i)) & 255);
    b.push(0, 0, 0, 0);
    for (i = 0; i < b.length; i += 64) {
      m = [];
      for (j = 0; j < 16; j += 1) m[j] = b[i + j * 4] | b[i + j * 4 + 1] << 8 | b[i + j * 4 + 2] << 16 | b[i + j * 4 + 3] << 24;
      a = h[0]; x = h[1]; c = h[2]; d = h[3];
      for (j = 0; j < 64; j += 1) {
        if (j < 16) { f = (x & c) | (~x & d); g = j; }
        else if (j < 32) { f = (d & x) | (~d & c); g = (5 * j + 1) % 16; }
        else if (j < 48) { f = x ^ c ^ d; g = (3 * j + 5) % 16; }
        else { f = c ^ (x | ~d); g = 7 * j % 16; }
        t = d; d = c; c = x;
        f = (a + f + K[j] + m[g]) | 0;
        g = S[j >> 4][j % 4];
        x = (x + (f << g | f >>> (32 - g))) | 0;
        a = t;
      }
      h[0] = (h[0] + a) | 0; h[1] = (h[1] + x) | 0; h[2] = (h[2] + c) | 0; h[3] = (h[3] + d) | 0;
    }
    for (i = 0; i < 4; i += 1) for (j = 0; j < 4; j += 1) out += ('0' + ((h[i] >>> (8 * j)) & 255).toString(16)).slice(-2);
    return out;
  }

  /* 유형 묶음(서버 lec_omr_stu 와 같음) */
  var GRP = { R01: 'c', R03: 'c', R05: 'c', R06: 'c', R07: 'c', R18: 'c', R19: 'c', R02: 'i', R04: 'i', R13: 'i', R14: 'i', R22: 'i', R24: 'i', R15: 'f', R16: 'f', R17: 'f', R21: 'f', R11: 'g', R12: 'g', R20: 'g', R08: 'd', R09: 'd', R10: 'd', R23: 'd', V01: 'g', V02: 'g', V03: 'g', V04: 'g', G01: 'g', G02: 'g', G03: 'g', G04: 'g' };
  var GORD = ['l', 'c', 'i', 'f', 'g', 'd'];
  var SELF = '', OAS = false, NOFN = false;   /* 주소의 oself · oas · oselfno(칸은 있는데 새 함수가 없는 서버) */
  try { SELF = (/[?&]oself=([hm0])(?:&|$)/.exec(w.location.search) || [])[1] || ''; OAS = !SELF || /[?&]oas=1(?:&|$)/.test(w.location.search); NOFN = /[?&]oselfno=1(?:&|$)/.test(w.location.search); } catch (e0) { OAS = true; }
  function grp(ty) { return /^L\d\d$/.test(ty) ? 'l' : GRP[ty] || ''; }

  /* ================================================================ 선생님이 보는 지난 회차(지은 값 · 학생 앱에는 안 나옴 · 학생 한 명 창 lec_omr_stu 에만 더해짐)
     rd = [달, 날, 걸린 초, 틀린 번호와 막힌 곳(- = 말하지 않음)] · vo = 다시 풀 때 뜻을 틀린 어휘(문항: 낱말들) */
  var PAST = {
    /* 김하늘 = 논리로 쏠림 · 빈칸과 함축 의미가 유난히 약함 · 학생 앱의 시험이 쓰는 지금 과제(O3 O4 O5)는 이 창의 셈에서 뺌(아래 skip) */
    's1001|김하늘': { rd: [
      [3, 26, 4260, '21s3 22v2 23l1 24l1 30s3 31l3 32v3 33t2 34m1 35v1 36l2 38s3 39l2 41l1 44-'],
      [4, 23, 4320, '21v2 24v3 25- 27o3 29s4 31o2 32l3 33o2 36l2 38l2 39l2 40l3 42l2'],
      [6, 11, 4200, '20l1 21l3 24l1 30v1 31l3 32o4 33l3 36l2 37l2 38v2 40o1'],
      [7, 14, 4180, '21l1 23l1 29s1 32v4 33s4 34s1 36v1 38v2 44t1 45t1'],
      [9, 16, 4215, '29s4 31l3 32l3 36m1 38l2 39l2 43- 44t1'],
      [10, 20, 4120, '30l2 32o1 33v1 36v1 42l2']],
      wk: 'i', ex: { l: 8, c: 30, i: 39, f: 50, g: 47, d: 14 },
      vo: '18:attach,available 19:tightly,applause 20:absorb,delay,bend 21:messy,opposite,drafts 22:notices,figure 23:bare,flood 24:blame,hardly 30:compete,relationship 31:include,required 32:puddle,remove 35:responsible,prevent,fair 36:complained,orchard,recovered 38:shortcuts,allows 40:talent,tended,confusion 41:exchange' },
    /* 정단비 = 막힌 곳이 고름 · 유난히 약한 유형 없음 */
    's1005|정단비': { rd: [
      [6, 12, 4200, '20o2 21l1 24o4 25- 29s4 31s3 32t1 33m3 36v1 41l1'],
      [7, 15, 4195, '19o1 29s1 32s4 33t2 35v1 36s3 38t2 39v3 43-'],
      [9, 17, 4210, '27v2 30m1 31m1 36v1 38t2 39l2 40s2 44-'],
      [10, 21, 4205, '21v2 23o4 24o1 32l3 36l2 42l2']],
      wk: null, ex: { l: 9, c: 23, i: 42, f: 40, g: 37, d: 11 }, vo: '22:silence 23:pleasant 26:hired,repair 31:blank 36:orchard 38:notice 41:hallway,formal' },
    /* 박구름 = 두 회차뿐 */
    's1003|박구름': { rd: [[9, 18, 4230, '21t2 29v1 32s3 36m1 40v2'], [10, 22, 4190, '24o2 31l3 32s4 36l2']], wk: null, ex: {}, vo: '26:popular 32:detail 41:formal' }
  };

  w.LecMockOmr = function (H) {
    var isArr = H.isArr, isObj = H.isObj, clone = H.clone, str = H.str, of = H.liOf;
    function h5(s) { return md5(H.utf8(s)); }
    function sec() { return Math.floor(H.nowMs() / 1000); }
    function ep(v) { return v ? Math.floor(H.tms(v) / 1000) : null; }
    function num(v, lo, hi) { var x = typeof v === 'number' || typeof v === 'string' ? String(v) : ''; return /^-?\d{1,6}$/.test(x) && +x >= lo && +x <= hi ? +x : null; }   /* 서버의 lec__omr_int */
    function on(v) { return v === 1 || v === true || v === '1' || v === 'true'; }
    function E(e, f) { return f ? { ok: false, err: e, f: f } : { ok: false, err: e }; }   /* input 이면 f = 틀린 칸 */
    function tkey(o, sid) { return o.id + '|' + sid; }
    /* 이 학생에게 보이는 과제: 지금 반에 열린 것 · 이미 채점한 것은 반을 옮겨도 계속 보임(숨긴 것과 공개 전은 빼고) */
    function sees(d, o, sid, cls) { var t = d.om.tr[tkey(o, sid)]; return !!o.self && !!t || H.liVis(o, cls) || !o.hidden && o.posted_on <= H.today() && !!(t && t.graded_at); }
    function inn(a, v) { return !!a && a.indexOf(v) >= 0; }
    /* SF1 스스로 풀기: 급(주소의 oself) · 자기 급의 열쇠인가 · 열어도 되나(보이는 과제이거나 자기 급의 self 줄) */
    function lvOf() { return SELF === 'h' ? '고1' : SELF === 'm' ? '중' : ''; }
    function own(k) { return !!SELF && !!lvOf() && (k.kd === 'mock' ? k.grade === lvOf() : k.kd === 'test' && k.rk.slice(0, 2) === (lvOf() === '중' ? 'tm' : 'te')); }
    function may(d, o, sid, cls) { return sees(d, o, sid, cls) || !!o.self && own(key(d, o.key)) && !d.om.omr.some(function (y) { return !y.self && y.key === o.key && sees(d, y, sid, cls) && (y.nos.length === o.nos.length || !(d.om.tr[tkey(y, sid)] || {}).graded_at); }); }   /* 과제로 나가 있으면 그 과제로만 */
    function fill(n, v) { var a = []; while (a.length < n) a.push(v); return a; }

    /* ---------------------------------------------------------------- 셈 */
    function key(d, id) { return of(d.om.key, id); }
    function acc(a) {   /* 정답 글 → 맞는 번호들 · 채점에서 빼면 null */
      if (a === '-' || a === '' || a == null) return null;
      if (a === '*') return [1, 2, 3, 4, 5];
      return a.split(',').map(Number);
    }
    function ansOf(k, no) { return acc(k.ans[no - k.no1]); }
    function rgt(k, no, p) { return k.ans[no - k.no1] === '*' || inn(ansOf(k, no), p); }   /* 모두 맞음 = 비워도 맞음 */
    function cardOf(k, no) { return k.kd === 'test' ? (k.rk === TKEY.rk && TQ[no] || null) : k.kd === 'mock' && Q[k.rk] && Q[k.rk][no] ? Q[k.rk][no] : null; }
    function tyOf(k, no) { return str(k.ty[no - k.no1]) || (cardOf(k, no) || {}).ty || ''; }   /* 답안지의 유형이 먼저 · 없으면 카드의 것 */
    function skOf(k, nos) { return nos.filter(function (n) { return !ansOf(k, n); }); }
    function nosTx(a) {
      var h = [], i, s = a[0];
      for (i = 1; i <= a.length; i += 1) {
        if (i < a.length && a[i] === a[i - 1] + 1) continue;
        h.push(s === a[i - 1] ? String(s) : a[i - 1] === s + 1 ? s + ', ' + a[i - 1] : s + '~' + a[i - 1]);
        s = a[i];
      }
      return h.join(', ');
    }
    function full(k, o) { return k.kd === 'mock' && o.nos.length === 45 && o.nos[0] === 1 && o.nos[44] === 45; }
    function srcOf(k) { return k.kd === 'mock' ? k.yy + '년 ' + k.mm + '월 ' + k.grade : ''; }
    function flow(t) {   /* 지금까지 흐른 초 = 시각으로 셈 */
      var u = t.used;
      if (t.run_at && !t.graded_at) u += Math.floor((H.nowMs() - H.tms(t.run_at)) / 1000);
      return Math.max(0, Math.min(14400, u));
    }
    function dayOf(ts) { return H.L().isoDay(H.tms(ts)); }
    function gradeOf(p) { return p == null ? null : p >= 90 ? 1 : p >= 80 ? 2 : p >= 70 ? 3 : p >= 60 ? 4 : p >= 50 ? 5 : p >= 40 ? 6 : p >= 30 ? 7 : p >= 20 ? 8 : 9; }
    /* 제한 시간 안의 답 */
    function limPick(t, i, lim) { return t.lp[i] >= 0 ? t.lp[i] : t.at[i] >= 0 && t.at[i] <= lim ? t.pick[i] : 0; }
    function resOf(d, o, k, t) {
      var sk = skOf(k, o.nos), lim = o.mins ? o.mins * 60 : null, bad = [], ok = 0, pt = null, lpt = null, lok = null, L2, P;
      if (!t || !t.graded_at) return null;
      P = full(k, o) && !sk.length && k.p3.length === 10;   /* 다 더해 100점일 때만 */
      L2 = !!(t.clk && lim && t.used > lim && t.at.some(function (v) { return v >= 0; }));
      if (P) pt = 0;
      if (L2) { lok = 0; if (P) lpt = 0; }
      o.nos.forEach(function (n, i) {
        var s = inn(k.p3, n) ? 3 : 2;
        if (inn(sk, n)) return;
        if (rgt(k, n, t.pick[i])) { ok += 1; if (P) pt += s; } else bad.push(n);
        if (L2 && rgt(k, n, limPick(t, i, lim))) { lok += 1; if (P) lpt += s; }
      });
      return { ok: ok, n: o.nos.length - sk.length, pt: pt, gr: gradeOf(pt), lok: lok, lpt: lpt, used: t.used, late: !!o.due_on && dayOf(t.graded_at) > o.due_on, bad: bad, left: bad.filter(function (n) { return !(t.fix && t.fix[n] && !t.fix[n].n); }) };   /* n = 물을 것이 남음 */
    }
    function stOf(t, r) { return !t ? 0 : t.graded_at ? (r.left.length ? 2 : 3) : 1; }
    function cut(c, no) { var j = clone(c.j); if (no) { delete j.e; delete j.f; delete j.ol; delete j.sc; } return j; }
    function bare(j) { j = clone(j); ['gl', 'kn', 'km', 'kv', 'ol', 'fs'].forEach(function (x) { delete j[x]; }); return j; }   /* 종이와 선생님 화면에는 안 보냄 */
    var GEU = ['R03', 'R04', 'R05', 'R06', 'R07', 'R13', 'R14', 'R18', 'R19'];   /* 근거를 쓰는 유형 */
    function left(s, n) { return (s.match(/[\ud800-\udbff][\udc00-\udfff]|[^]/g) || []).slice(0, n).join(''); }   /* 글자 수로 자름(두 칸짜리 글자도 하나로 셈) */
    function fxOf(k, no, x, c) {   /* 없는 것은 칸도 없음 · 물을 것이 남았으면(nx) 정답도 맞았는지도 알리지 않음 · c 막힌 곳 */
      var o = { p: x.p, e: x.e == null ? null : x.e };
      if (x.k != null) o.k = x.k;
      if (x.l) o.l = x.l;
      if (x.w) o.w = x.w;
      if (x.m != null) o.m = x.m;
      if (x.n) { o.nx = 1; return o; }
      o.a = ansOf(k, no); o.r = inn(ansOf(k, no), x.p) ? 1 : 0; o.v = x.v || null;
      if (x.g != null) o.g = x.g;
      if (c) o.c = c;
      return o;
    }

    /* ---------------------------------------------------------------- 막힌 곳(12-30): v 어휘 · s 구문 · l 논리 · o 보기 · t 시간 · m 실수 + 세부 번호
       저장하지 않고 그때그때 셈 · 문항마다 하나 = 먼저 막힌 곳 · 서버의 lec__omr_stk · lec__omr_pace · lec__omr_slip · lec__omr_why 와 한 줄씩 같음 */
    function seen(k, n) { var c = cardOf(k, n), j = c && c.j; return !!(j && j.kn != null && j.kv && j.km); }   /* 뜻을 물을 수 있는 카드 */
    function flowTy(ty) { return /^R(12|15|16|17|20|21)$/.test(ty); }
    function stuck(k, n, x) {   /* '=' = 다시 푸니 맞음 · null = 말하지 않음 */
      var c = cardOf(k, n), j = c && c.j, ty = tyOf(k, n), rt = inn(ansOf(k, n), x.p), i, v;
      if (!j) return rt ? '=' : null;
      if (k.kd === 'test') return rt ? '=' : /^V/.test(ty) ? 'v' : /^G/.test(ty) ? 's' : null;   /* SF1: 근거 칸이 없는 카드 */
      if (x.l && x.l.length >= 5) return 'v1';
      if (ty === 'R11') return !rt || inn(x.v, 0) ? 's' + (j.fs || '') : !x.v && j.f ? null : '=';
      if (x.l && x.l.some(function (y) { return y.charAt(0) === '*'; })) return 'v2';
      if (x.l) {
        if (!x.w) return rt && x.e !== 0 ? '=' : null;
        for (i = 0; i < x.w.length; i += 1) if (x.w[i]) { v = x.w[i] < 3 && j.kv && j.kv[i] ? j.kv[i][2 * x.w[i] + 1] : ''; return v === '*' ? 'v4' : v ? 'v3' : 'v2'; }
        if (x.m) return 's' + (j.km ? j.km[x.m === 3 ? 5 : 2 * x.m] : '');
      } else if (isArr(x.v) && x.v.filter(function (y) { return y === 0; }).length >= 2) return 'v2';   /* 옛 꼴: 어휘 셋 */
      if (x.e === 0) return flowTy(ty) ? 'l2' : 'l1';
      if (rt) return '=';
      return /^R(04|13|14|18)$/.test(ty) ? 'l3' : flowTy(ty) ? 'l2' : /^R(08|09|10)$/.test(ty) ? 'o3' : 'o' + (x.p && j.ol && j.ol[x.p - 1] || '');
    }
    function more1(k, n, x) {   /* 더 물을 것이 있나: 어휘 둘과 문장 뜻 → (논리이고 근거를 쓰는 유형이면) 근거 한 줄 */
      var z;
      if (!x.l || !seen(k, n) || tyOf(k, n) === 'R11') return false;
      z = stuck(k, n, x);
      return x.w ? !!z && z.charAt(0) === 'l' && x.g == null && inn(GEU, tyOf(k, n)) : z === null;
    }
    function med(a) { var n = a.length, i = Math.floor((n - 1) / 2); a = a.slice().sort(function (x, y) { return x - y; }); return !n ? 0 : n % 2 ? a[i] : a[i] + (a[i + 1] - a[i]) * 0.5; }
    /* 문항마다 쓴 초 → {b 빈칸의 이름, q {번호: 't' 막판에 몰아서 고름 · 'm3' 서둘러 고름}} */
    function paceOf(o, k, t) {
      var lim = o.mins ? o.mins * 60 : null, a = [], g = [], q = {}, pv = 0, sec = [], ng = 0, m, sh, big = 0, blank = 0, sk = skOf(k, o.nos);
      function rd(n) { return k.kd !== 'mock' || n >= 18; }
      if (!t.clk) return { b: 't', q: q };
      if (lim && lim - t.used > 180) return { b: 'm', q: q };   /* 3분 넘게 남기고 낸 빈칸 */
      o.nos.forEach(function (n, i) { if (t.at[i] >= 0) a.push([t.at[i], i, n]); });
      a.sort(function (x, y) { return x[0] - y[0] || x[1] - y[1]; });
      a.forEach(function (x, i) { if (i && x[0] - a[i - 1][0] <= 10) g[g.length - 1].push(x); else g.push([x]); });   /* 10초 안에 이어 누른 것은 한 묶음 */
      g.forEach(function (x) {
        var e = x[x.length - 1][0], s = (e - pv) / x.length;
        pv = e;
        if (x.some(function (y) { return rd(y[2]); })) ng += 1;
        x.forEach(function (y) { if (rd(y[2])) sec.push([y[2], s, x.length, y[0]]); });
      });
      m = med(sec.map(function (x) { return x[1]; }));
      if (sec.length < 6 || ng * 2 < sec.length || m < 15) return { b: 't', q: q };   /* 종이에 풀고 한꺼번에 적은 것 = 잴 수 없음 */
      sh = Math.max(m / 4, 15);
      sec.forEach(function (x) {
        if (x[1] < sh) { if (lim && x[3] <= lim && x[3] >= lim - 180) { q[x[0]] = 't'; blank += 1; } else if (x[2] === 1) q[x[0]] = 'm3'; }
        if (x[1] >= Math.max(m * 2.5, 180)) big += x[1] - m;
      });
      o.nos.forEach(function (n, i) { if (rd(n) && !inn(sk, n) && finOf(o, t, i) === 0) blank += 1; });
      return { b: big > 0 && big >= 0.5 * m * blank ? 't1' : 't2', q: q };
    }
    function finOf(o, t, i) { var lim = o.mins ? o.mins * 60 : null; return t.clk && lim && t.used > lim ? limPick(t, i, lim) : t.pick[i]; }   /* 제한 시간이 끝났을 때의 답 */
    function slipOf(o, k, t) {   /* 이어진 다섯 문항 이상이 옆 번호의 정답과 같고 그 가운데 넷 이상 틀림 → {번호: 1} */
      var q = {};
      [1, -1].forEach(function (s) {
        var run = [];
        function end() { var b = run.filter(function (y) { return !y[1]; }); if (run.length >= 5 && b.length >= 4) b.forEach(function (y) { q[y[0]] = 1; }); run = []; }
        o.nos.forEach(function (n, i) {
          var x = n + s >= k.no1 && n + s < k.no1 + k.n ? ansOf(k, n + s) : null, y = ansOf(k, n);
          if (run.length && run[run.length - 1][0] !== n - 1) end();
          if (y && x && x.length === 1 && t.pick[i] === x[0]) run.push([n, inn(y, t.pick[i])]); else end();
        });
        end();
      });
      return q;
    }
    function whyOf(o, k, t, r) {   /* {번호: 막힌 곳} · 다시 풀지 않은 것과 잴 수 없는 것은 없음 */
      var out = {}, P = paceOf(o, k, t), Z = slipOf(o, k, t);
      r.bad.forEach(function (n) {
        var x = t.fix && t.fix[n], i = o.nos.indexOf(n), ty = tyOf(k, n), c = cardOf(k, n), z;
        if (!x || x.n) return;
        z = stuck(k, n, x);
        if (z === '=') {
          if (finOf(o, t, i) === 0) z = /^L/.test(ty) || k.kd === 'test' && !o.mins ? null : P.b;   /* 듣기의 빈칸 · 시간이 없는 시험의 빈칸은 시간 탓이 아님 */
          else if (Z[n]) z = 'm2';
          else if (t.fp && t.fp[i] && t.fp[i] !== t.pick[i] && rgt(k, n, t.fp[i])) z = 'm1';
          else if (P.q[n]) z = P.q[n] === 't' ? P.b : 'm3';
          else if (!c) z = null;
          else z = /^R(08|09|10)$/.test(ty) && k.kd !== 'test' ? 'o3' : c.j.ol && t.pick[i] && c.j.ol[t.pick[i] - 1] ? 'o' + c.j.ol[t.pick[i] - 1] : 'm';
        }
        if (z) out[n] = z;
      });
      if (r.lok != null) o.nos.forEach(function (n, i) { if (!inn(skOf(k, o.nos), n) && rgt(k, n, t.pick[i]) && !rgt(k, n, limPick(t, i, o.mins * 60))) out[n] = P.b; });   /* 끝에는 맞고 제한 시간 안의 답으로는 틀린 것 */
      return out;
    }
    /* 눌러 본 어휘 ['*reward', 'adapt' …]: 그 카드의 뜻 풀이에 있고 세는 말만 · 마흔 개까지 */
    function words(k, n, v) {
      var c = cardOf(k, n), g = c && c.j.gl || {}, no = {}, i, out = [];
      for (i in g) if (H.has(g, i) && g[i].charAt(0) !== '.') no[i.split('|')[0]] = 1;
      v.slice(0, 40).forEach(function (x) { var s, b; if (typeof x !== 'string') return; s = x.charAt(0) === '*'; b = s ? x.slice(1) : x; if (no[b] === 1) { no[b] = 2; out.push(x); } });
      return out;
    }
    function fixPut(k, n, x) {   /* 다시 고르기 = 번호마다 처음 한 번 · l 이 있으면 새 꼴 */
      var f = { p: num(x.p, 0, 5), e: num(x.e, 0, 1) };
      if (num(x.k, 0, 99) !== null) f.k = num(x.k, 0, 99);
      if (isArr(x.l)) f.l = words(k, n, x.l);
      else {   /* 옛 꼴: 어휘 셋과 근거까지 한 번에 */
        f.v = bits(x.v);
        if (typeof x.g === 'string' && inn(GEU, tyOf(k, n))) f.g = left(txt(x.g), 100);
      }
      if (more1(k, n, f)) f.n = 1;
      return f;
    }
    function stpPut(k, n, f, y) {   /* 그다음 걸음 · 물을 것이 남은 때만 · 바뀐 것이 있으면 true */
      var c = cardOf(k, n), w, m, v;
      if (tyOf(k, n) === 'R11') { v = bits(y.v); if (v && !f.v) { f.v = v; return true; } return false; }
      if (!f.n) return false;
      if (!f.w) {
        w = isArr(y.w) && y.w.length === c.j.kv.length && y.w.every(function (x) { return num(x, 0, 3) !== null; }) ? y.w.map(Number) : null;
        m = num(y.m, 0, 3);
        if (!w || (m === null && !w.some(function (x) { return x; }))) return false;
        f.w = w;
        if (!w.some(function (x) { return x; })) f.m = m;
      } else {
        if (typeof y.g !== 'string') return false;
        f.g = left(txt(y.g), 100);
        if (num(y.k, 0, 99) !== null) f.k = num(y.k, 0, 99);
      }
      delete f.n;
      if (more1(k, n, f)) f.n = 1;
      return true;
    }

    /* ---------------------------------------------------------------- 확인 시험 */
    function chkMade(d, o, k, sid, cls, bad, graded) {
      var out = {}, used = {}, yet = {}, it = [], tx = {}, i;
      d.om.omr.forEach(function (x) {   /* 이 학생 반에 과제로 나갔거나 이 학생이 푼 (회차, 번호) */
        var y = key(d, x.key), z = d.om.tr[tkey(x, sid)];
        if (y && y.kd === 'mock' && x.id !== o.id && x.class_ids.some(function (c) { return inn(cls, c); }) && !(z && z.graded_at)) x.nos.forEach(function (n) { yet[y.rk + '|' + n] = 1; });   /* 아직 채점하지 않은 과제의 문항 = 조건을 풀 때도 뺌 */
        if (y && y.kd === 'mock' && (x.class_ids.some(function (c) { return inn(cls, c); }) || d.om.tr[tkey(x, sid)])) x.nos.forEach(function (n) { out[y.rk + '|' + n] = 1; });
      });
      for (i in d.om.chk) if (H.has(d.om.chk, i) && i.slice(i.indexOf('|') + 1) === sid && i !== tkey(o, sid)) d.om.chk[i].it.forEach(function (x) { used[x.rk + '|' + x.no] = 1; });
      function same(a, b) { return a === b || (/^R1[34]$/.test(a) && /^R1[34]$/.test(b)); }
      function find(no, ty, loose) {
        var a = [];
        d.om.key.forEach(function (y) {
          var n, c, q;
          if (y.kd !== 'mock' || y.grade !== k.grade || y.rk === k.rk || !Q[y.rk]) return;
          for (n in Q[y.rk]) {
            if (!H.has(Q[y.rk], n)) continue;
            c = Q[y.rk][n]; q = y.rk + '|' + n;
            if (!same(c.ty, ty) || it.some(function (z) { return z.rk === y.rk && z.no === +n; }) || yet[q] || (!loose && (out[q] || used[q]))) continue;
            if (!ansOf(y, +n) || y.ans[n - y.no1] === '*') continue;   /* 정답이 하나로 정해지지 않은 것은 안 씀 */
            if (tx[c.j.s[0]]) continue;   /* 연습 자료에만 있는 일: 여러 회차가 같은 글을 나눠 씀 → 같은 글이 두 번 나오지 않게(서버에는 없는 줄) */
            a.push([+n === no ? 0 : 1, h5(sid + y.rk + n), y.rk, +n, c.j.s[0]]);
          }
        });
        a.sort(function (x, y) { return x[0] - y[0] || (x[1] < y[1] ? -1 : x[1] > y[1] ? 1 : 0); });
        return a[0] || null;
      }
      bad.forEach(function (n) { var c = cardOf(k, n); if (c) tx[c.j.s[0]] = 1; });
      if (!k.grade) return null;
      bad.forEach(function (n) {
        var ty = tyOf(k, n), x;
        if (it.length >= 20 || !ty) return;
        x = find(n, ty, false) || find(n, ty, true);
        if (x) { it.push({ rk: x[2], no: x[3], f: n }); if (!/^R(19|20)$/.test(ty)) tx[x[4]] = 1; }
      });
      if (!it.length) return null;
      return { open_on: H.L().addDays(dayOf(graded), 7), it: it, vo: null, pick: fill(it.length, 0), vp: null, first_at: null, last_at: null, graded_at: null, printed_at: null };
    }
    /* 세 걸음에서 틀린 어휘(번호 차례 · 스무 개까지 · 어법은 어휘 걸음이 없음) → [[낱말, [뜻 셋 섞음], 바른 자리]] */
    function missed(j, x) {   /* 다시 풀 때 뜻을 틀렸거나 눌러 본 어휘 [어휘, 바른 뜻, 틀린 뜻, 틀린 뜻] · 눌러 본 것은 카드 v 에 있을 때만 틀린 뜻이 있음 */
      var a = [];
      if (isArr(x.v)) (j.v || []).forEach(function (v, i) { if (x.v[i] === 0) a.push(v); });
      if (x.w) (j.kv || []).forEach(function (v, i) { if (x.w[i]) a.push([v[0], v[1], v[2], v[4]]); });
      (x.l || []).forEach(function (y) {
        var b = y.replace('*', ''), i, g = null, v;
        for (i in j.gl) if (H.has(j.gl, i) && i.split('|')[0] === b) g = [b, j.gl[i], '', '', i.split('|')];
        v = g && (j.v || []).filter(function (z) { return inn(g[4], z[0].toLowerCase()); })[0];
        if (v) a.push(v); else if (g) a.push(g);
      });
      return a;
    }
    function voMade(d, o, k, sid, t) {
      var a = [], seen = {};
      o.nos.forEach(function (n) {
        var x = t && t.fix && t.fix[n], c = cardOf(k, n);
        if (!x || !c || tyOf(k, n) === 'R11') return;
        missed(c.j, x).forEach(function (v) {   /* 틀린 뜻 둘이 있는 것만 */
          var m, q = v[0].toLowerCase();
          if (!v[3] || seen[q] || a.length >= 20) return;
          seen[q] = 1;
          m = [1, 2, 3].map(function (y) { return [h5(sid + '|' + v[0] + '|' + y), y]; }).sort(function (p, z) { return p[0] < z[0] ? -1 : 1; }).map(function (y) { return y[1]; });   /* 1 = 바른 뜻 */
          a.push([v[0], m.map(function (y) { return v[y]; }), m.indexOf(1) + 1]);
        });
      });
      return a;
    }
    /* 다시 고를 문항이 남아 있으면 적지 않고 그때그때 셈한 값 · 하나도 안 남았으면 그때 적음 · 학생이 첫 답을 저장할 때도 적음(voFix) */
    function voNow(d, o, k, sid, c) {
      var t = d.om.tr[tkey(o, sid)], r = c.vo ? null : resOf(d, o, k, t);
      if (r && !r.left.length) voFix(d, o, k, sid, c);
      return c.vo || voMade(d, o, k, sid, t);
    }
    function voFix(d, o, k, sid, c) { if (!c.vo) { c.vo = voMade(d, o, k, sid, d.om.tr[tkey(o, sid)]); c.vp = fill(c.vo.length, 0); } }
    function byRk(d, rk) { var i; for (i = 0; i < d.om.key.length; i += 1) if (d.om.key[i].rk === rk) return d.om.key[i]; return null; }
    function chkReady(c) { return c.open_on <= H.today() || !!c.printed_at; }
    function chkS(c) { return c.graded_at ? 2 : c.first_at ? 1 : 0; }
    function chkOk(d, c) { return c.graded_at ? c.it.filter(function (x, i) { return rgt(byRk(d, x.rk), x.no, c.pick[i]); }).length : null; }
    function chkMe(d, c) { return c ? { on: c.open_on, n: c.it.length, s: chkS(c), ok: chkOk(d, c), ready: chkReady(c) } : null; }

    /* ---------------------------------------------------------------- 학생이 보는 한 장 */
    function audOf(d, k, nos) {
      var i, a;
      if (k.kd === 'test') return nos.some(function (n) { return n <= TAU.n && /^L/.test(str(k.ty[n - k.no1])); }) ? TAU : null;
      if (k.kd !== 'mock') return null;
      for (i = 0; i < d.li.aud.length; i += 1) {
        a = d.li.aud[i];
        if (a.grade === k.grade && a.yy === k.yy && a.mm === k.mm && a.st === 'ok') return nos.some(function (n) { return n >= 1 && n <= a.ans.length && !/^R/.test(str(k.ty[n - k.no1])); }) ? a : null;
      }
      return null;
    }
    function one(d, o, sid) {
      var k = key(d, o.key), t = d.om.tr[tkey(o, sid)] || null, r = resOf(d, o, k, t), sk = skOf(k, o.nos), au = audOf(d, k, o.nos), n = o.nos.length, q = {}, fx = {}, aud = null, wy = r ? whyOf(o, k, t, r) : {};
      if (r) r.bad.forEach(function (x) {
        var c = cardOf(k, x), f = t.fix && t.fix[x];
        if (c) q[x] = cut(c, !f || f.n);
        if (f) fx[x] = fxOf(k, x, f, wy[x]);
      });
      else if (k.kd === 'test') o.nos.forEach(function (x) {   /* SF1: 채점 전에도 문제가 나옴 · 정답과 해설과 대본은 안 나감 */
        var c = cardOf(k, x);
        if (c) { q[x] = clone(c.j); HIDE.concat(['sc']).forEach(function (h) { delete q[x][h]; }); }
      });
      if (au) {
        aud = { id: au.id, n: au.ans.length, dur: au.dur, at: au.at, q: au.q };
        if (au.end) aud.end = au.end;
        if (r) aud.x = au.x.map(function (v, i) { return inn(o.nos, i + 1) && !inn(r.left, i + 1) ? v : null; });   /* 해설 그림: 틀렸는데 아직 다시 안 고른 번호는 null */
      }
      return {
        ok: true, now: sec(), id: o.id, title: o.title, kd: k.kd, src: srcOf(k), nos: o.nos, ty: o.nos.map(function (x) { return tyOf(k, x); }), sk: sk, n: n - sk.length, no: nosTx(o.nos),
        mins: o.mins, lim: o.mins ? o.mins * 60 : null, due: o.due_on, late: !!o.due_on && H.today() > o.due_on, full: o.nos.length === 45 && o.nos[0] === 1 && o.nos[44] === 45,
        aud: aud,
        me: { s: stOf(t, r), clk: !!(t && t.clk), used: t ? flow(t) : 0, run: !!(t && t.run_at && !t.graded_at), pz: t ? t.pz : 0, fa: t ? ep(t.first_at) : null, la: t ? ep(t.last_at) : null, pick: t ? t.pick : fill(n, 0), flag: t ? t.flag : fill(n, 0), at: t ? t.at : fill(n, -1), lp: t ? t.lp : fill(n, -1) },
        res: r, q: q, fx: fx, chk: chkMe(d, d.om.chk[tkey(o, sid)])
      };
    }
    function who(d, a, fn) {   /* 열쇠 → 동의 → 이 학생에게 보이는 것인지 */
      var st = H.sStart(d, a.p_key), o;
      if (st.e) return st.e;
      o = of(d.om.omr, a.p_id);
      return o && may(d, o, st.k.sid, st.k.cls) ? fn(o, st.k.sid, st.k) : E('none');
    }
    function pOf(o, t, sk) { return t ? t.pick.filter(function (v, i) { return v > 0 && !inn(sk, o.nos[i]); }).length : 0; }   /* 고른 수(빼는 번호는 안 셈) */
    function more(d, sid, cls, out) {
      var a = d.om.omr.filter(function (x) { return sees(d, x, sid, cls); }).sort(H.liOrd).slice(0, 60);
      out.omr = a.map(function (o) {
        var k = key(d, o.key), t = d.om.tr[tkey(o, sid)] || null, r = resOf(d, o, k, t), sk = skOf(k, o.nos);
        var z = { id: o.id, title: o.title, kd: k.kd, n: o.nos.length - sk.length, no: nosTx(o.nos), mins: o.mins, on: o.self && t ? dayOf(t.first_at) : o.posted_on, due: o.due_on, s: stOf(t, r), p: pOf(o, t, sk), ok: r ? r.ok : null, left: r ? r.left.length : null };
        if (o.self) z.self = true;
        return z;
      });
      if (SELF) out.self = selfNext(d, sid, cls);
      out.chk = d.om.omr.filter(function (x) { return sees(d, x, sid, cls); }).map(function (o) { return { o: o, c: d.om.chk[tkey(o, sid)] }; }).filter(function (x) { return x.c && chkReady(x.c) && !x.c.graded_at; })
        .sort(function (x, y) { return x.c.open_on < y.c.open_on ? -1 : x.c.open_on > y.c.open_on ? 1 : (x.o.at || 0) - (y.o.at || 0); }).map(function (x) { return { id: x.o.id, title: x.o.title, n: x.c.it.length, on: x.c.open_on, s: x.c.first_at ? 1 : 0 }; });
      return out;
    }
    /* SF1 스스로 풀기의 줄: 자기 급의 열쇠마다 하나 · 과제로 낸 시험은 그 과제의 것 · nx 권할 줄 */
    function newer(y, z) { return y.posted_on < z.posted_on ? 1 : y.posted_on > z.posted_on ? -1 : (z.at || 0) - (y.at || 0); }
    function selfRows(d, sid, cls) {
      return d.om.key.filter(function (k) { return own(k); }).map(function (k) {
        var o = d.om.omr.filter(function (x) { return x.self && x.key === k.id; })[0], t, r, sk, hw, nx, s0, f;
        if (!o) return null;
        /* 스스로 시작한 것은 그 줄 · 아니고 과제로 나가 있으면(시작 전이어도) 그 과제 · 여럿이면 모든 문항의 과제 → 채점한 것 → 나중에 만진 것 → 나중에 낸 것 */
        s0 = o; f = o.nos.length;
        function gr(y) { return !!(d.om.tr[tkey(y, sid)] || {}).graded_at; }
        hw = d.om.omr.filter(function (y) { return !y.self && y.key === k.id && sees(d, y, sid, cls) && (y.nos.length === f || !gr(y)); });   /* 일부 문항의 과제를 채점까지 마쳤으면 안 푼 시험 = 전체가 다시 나옴 */
        if (!d.om.tr[tkey(o, sid)] && hw.length) o = hw.slice().sort(function (y, z) {
          var u = d.om.tr[tkey(y, sid)] || {}, v = d.om.tr[tkey(z, sid)] || {}, p = u.last_at || '', q = v.last_at || '';
          return (z.nos.length === f) - (y.nos.length === f) || !!v.graded_at - !!u.graded_at || (p < q ? 1 : p > q ? -1 : 0) || newer(y, z);
        })[0];
        nx = hw.filter(function (y) { return !d.om.tr[tkey(y, sid)]; }).sort(newer)[0] || (hw.length ? null : s0);   /* 권할 때 여는 줄 · 시작한 과제뿐이면 권하지 않음 */
        if (d.om.omr.some(function (y) { var u = y.key === k.id && y.nos.length === f && d.om.tr[tkey(y, sid)]; return u && (u.graded_at || sees(d, y, sid, cls)); })) nx = null;   /* 다 풀었거나 푸는 중 */
        t = d.om.tr[tkey(o, sid)] || null; r = resOf(d, o, k, t); sk = skOf(k, o.nos);
        return { id: o.id, title: s0.title, kd: k.kd, n: o.nos.length - sk.length, no: nosTx(o.nos), mins: o.mins, yy: k.yy, mm: k.mm, s: stOf(t, r), p: pOf(o, t, sk), ok: r ? r.ok : null, left: r ? r.left.length : null, rk: k.rk, nx: nx && { id: nx.id, title: s0.title, kd: k.kd, n: nx.nos.length - skOf(k, nx.nos).length, no: nosTx(nx.nos), mins: nx.mins } };
      }).filter(function (x) { return x; }).sort(function (x, y) { return y.yy * 12 + y.mm - x.yy * 12 - x.mm || (x.rk < y.rk ? 1 : -1); });
    }
    /* 다음에 풀 것: 다음에 치를 달의 지난해 시험 → 그것을 풀었으면 같은 달의 앞선 해 → 나머지 가운데 가장 새것 */
    function selfNext(d, sid, cls) {
      var a = selfRows(d, sid, cls), t = H.today(), lo = (+t.slice(0, 4) - 1) * 12 + +t.slice(5, 7), b = a.filter(function (x) { return x.yy * 12 + x.mm >= lo; }).slice(-1)[0] || a[0], x;
      if (!b) return null;
      function un(y) { return !!y.nx; }
      x = (un(b) ? [b] : []).concat(a.filter(function (y) { return un(y) && y.mm === b.mm && y.yy < b.yy; }), a.filter(un))[0];
      if (!x) return null;
      x.nx.cnt = a.length;
      return x.nx;
    }
    function lec_omr_self(d, a) {
      var st = H.sStart(d, a.p_key);
      if (st.e) return st.e;
      return { ok: true, lv: lvOf(), rows: selfRows(d, st.k.sid, st.k.cls).map(function (x) { delete x.rk; delete x.nx; return x; }) };
    }
    function tryNew(n) { return { pick: fill(n, 0), flag: fill(n, 0), at: fill(n, -1), lp: fill(n, -1), fp: fill(n, 0), clk: false, used: 0, run_at: null, pz: 0, fix: {}, first_at: null, last_at: null, graded_at: null, done_at: null }; }
    function bits(v) { return isArr(v) && v.length >= 1 && v.length <= 6 && v.every(function (x) { return num(x, 0, 1) !== null; }) ? v.map(Number) : null; }   /* 걸음 결과: 1~6칸 · 0 과 1 */

    function lec_omr_open(d, a) { return who(d, a, function (o, sid) { return one(d, o, sid); }); }
    /* 차례 = 시작 → 답 → 시계 → 채점 → 다시 고르기 → 어법 두 걸음(서버의 lec_omr_save 와 한 줄씩 같음) */
    function lec_omr_save(d, a) {
      return who(d, a, function (o, sid, kk) {
        var p = a.p_d, k = key(d, o.key), id = tkey(o, sid), t = d.om.tr[id], now = H.pgts(H.nowMs()), r, f, c, u, b4, did = [], out, au, aud;
        function put(col, lo, hi) {
          if (isObj(p[col])) o.nos.forEach(function (n, i) { var v = H.has(p[col], n) ? num(p[col][n], lo, hi) : null; if (v !== null) t[col][i] = v; });
        }
        if (!isObj(p)) return E('input');
        if (!t) {
          if (on(p.start)) {   /* 줄은 «시작»으로만 생김 */
            t = d.om.tr[id] = tryNew(o.nos.length);
            t.first_at = t.last_at = now;
            if (on(p.clk) && o.mins) { t.clk = true; t.run_at = now; }
          } else return on(p.end) ? E('start') : { ok: true, now: sec(), me: { s: 0, used: 0, run: false } };
        }
        b4 = JSON.stringify(t);
        if (!t.graded_at) {
          put('pick', 0, 5); t.pick.forEach(function (v, i) { if (v && !t.fp[i]) t.fp[i] = v; }); put('flag', 0, 1);   /* fp = 처음 고른 답 */
          put('at', -1, 14400); put('lp', -1, 5);
          if (t.clk) {
            f = flow(t); u = num(p.used, 0, 999999);
            if (u !== null && (u > f || (u < f && t.run_at && num(p.run, 0, 1) !== null))) { f = t.used = Math.min(14400, Math.max(t.used, u)); if (t.run_at) t.run_at = now; }   /* 줄여 보낸 것은 멈춤 · 이어서와 함께 온 것만 */
            u = num(p.run, 0, 1);
            if (u === 0 && t.run_at) { t.used = f; t.run_at = null; t.pz += 1; } else if (u === 1 && !t.run_at) t.run_at = now;
            t.pz = Math.max(t.pz, num(p.pz, 0, 999) || 0);
          }
          if (on(p.end)) {
            t.used = flow(t); t.run_at = null; t.graded_at = now;
            c = d.om.chk[id] ? null : chkMade(d, o, k, sid, kk.cls, resOf(d, o, k, t).bad, now);
            if (c) d.om.chk[id] = c;
          }
        }
        if (t.graded_at) {
          resOf(d, o, k, t).bad.forEach(function (n) {
            var x = isObj(p.fix) ? p.fix[n] : null, y = isObj(p.stp) ? p.stp[n] : null;
            if (isObj(x) && (t.fix[n] || num(x.p, 0, 5) !== null)) { did.push(n); if (!t.fix[n]) t.fix[n] = fixPut(k, n, x); }
            if (isObj(y) && t.fix[n]) { if (!inn(did, n)) did.push(n); stpPut(k, n, t.fix[n], y); }
          });
        }
        r = resOf(d, o, k, t);
        if (r && !r.left.length && !t.done_at) t.done_at = now;
        if (JSON.stringify(t) !== b4) t.last_at = now;
        if (on(p.end)) return one(d, o, sid);
        out = { ok: true, now: sec(), me: { s: stOf(t, r), used: flow(t), run: !!t.run_at } };
        if (!r || !(H.has(p, 'fix') || H.has(p, 'stp'))) return out;
        out.res = r; out.fx = {}; out.q = {}; out.x = {}; out.chk = chkMe(d, d.om.chk[id]);
        aud = audOf(d, k, o.nos); u = whyOf(o, k, t, r);
        did.forEach(function (n) {
          c = cardOf(k, n); au = aud && aud.x[n - 1];
          out.fx[n] = fxOf(k, n, t.fix[n], u[n]);
          if (t.fix[n].n) return;
          if (c) { out.q[n] = { e: c.j.e }; ['f', 'ol', 'sc'].forEach(function (z) { if (c.j[z]) out.q[n][z] = c.j[z]; }); }
          if (au && n <= aud.ans.length) out.x[n] = au;   /* 듣기 번호의 해설 그림 [폭, 높이] */
        });
        return out;
      });
    }

    var HIDE = ['e', 'f', 'k', 'w', 'kw', 'b1', 'cl', 'cw', 'r', 'v', 'gl', 'kn', 'km', 'kv', 'ol', 'fs'], EX = ['k', 'w', 'kw', 'e', 'f', 'b1', 'cl', 'cw'];
    function chkOne(d, o, sid, c, vo) {
      var k = key(d, o.key), rd = chkReady(c), g = !!c.graded_at, r = null, V = c.vo || vo || [], out;
      out = { ok: true, now: sec(), id: o.id, title: o.title, on: c.open_on, ready: rd, n: c.it.length, it: [], vo: [], me: { s: chkS(c), pick: c.pick, vp: V.map(function (x, i) { return c.vp && c.vp[i] || 0; }), la: ep(c.last_at) }, res: null, a: null, ex: null, va: null };
      if (!rd) return out;
      out.it = c.it.map(function (x) {
        var y = byRk(d, x.rk), q = clone(Q[x.rk][x.no].j);
        HIDE.forEach(function (h) { delete q[h]; });
        return { ty: Q[x.rk][x.no].ty, src: srcOf(y) + ' ' + x.no + '번', f: x.f, q: q };
      });
      out.vo = V.map(function (x) { return [x[0], x[1]]; });
      if (g) {
        r = { ok: chkOk(d, c), n: c.it.length, vok: V.filter(function (x, i) { return c.vp && c.vp[i] === x[2]; }).length, vn: V.length };
        out.res = r;
        out.a = c.it.map(function (x) { return ansOf(byRk(d, x.rk), x.no); });
        out.ex = c.it.map(function (x) { var j = Q[x.rk][x.no].j, e = {}; EX.forEach(function (h) { if (j[h] !== undefined) e[h] = clone(j[h]); }); return e; });
        out.va = V.map(function (x) { return x[2]; });
      }
      return k ? out : E('none');
    }
    function lec_omr_chk_open(d, a) {
      return who(d, a, function (o, sid) {
        var c = d.om.chk[tkey(o, sid)];
        if (!c) return E('none');
        return chkOne(d, o, sid, c, chkReady(c) ? voNow(d, o, key(d, o.key), sid, c) : null);
      });
    }
    function lec_omr_chk_save(d, a) {
      return who(d, a, function (o, sid) {
        var c = d.om.chk[tkey(o, sid)], p = a.p_d, now = H.pgts(H.nowMs()), b4;
        function put(col, hi) { if (isObj(p[col])) c[col].forEach(function (x, i) { var v = H.has(p[col], i) ? num(p[col][i], 0, hi) : null; if (v !== null) c[col][i] = v; }); }
        if (!isObj(p)) return E('input');
        if (!c) return E('none');
        if (!chkReady(c)) return E('early');
        /* 0보다 큰 첫 답이나 end 가 올 때만 어휘를 굳힘 · 빈 저장으로는 다시 고를 문항이 남은 동안 안 굳힘(서버와 같음) */
        b4 = JSON.stringify(c);
        if (on(p.end) || ['pick', 'vp'].some(function (q) { return isObj(p[q]) && Object.keys(p[q]).some(function (x) { return +p[q][x] > 0; }); })) voFix(d, o, key(d, o.key), sid, c); else voNow(d, o, key(d, o.key), sid, c);
        if (!c.graded_at) {
          put('pick', 5); put('vp', 3);
          if (on(p.end)) c.graded_at = now;
          if (!c.first_at && (c.graded_at || c.pick.concat(c.vp).some(function (v) { return v > 0; }))) c.first_at = now;
          if (JSON.stringify(c) !== b4) c.last_at = now;
        }
        return on(p.end) ? chkOne(d, o, sid, c) : { ok: true, now: sec() };
      });
    }

    /* ================================================================ 선생님 */
    function stf(fn) { return function (d, a) { return H.me() ? fn(d, a || {}, H.me()) : E('forbidden'); }; }
    function used(d, id) { return d.om.omr.filter(function (x) { return !x.self && x.key === id; }).length; }
    function mineK(k, me) { return k.kd === 'mock' ? H.sAdmin() : H.sAdmin() || k.by === me.name; }
    function clsTx(d, r, cls) { return H.classRows(d).filter(function (c) { return inn(r.cls, c.id) && inn(cls, c.id); }).map(function (c) { return c.name; }).join(' · '); }
    function ordK(a, b) { return (a.kd === 'mock' ? 0 : 1) - (b.kd === 'mock' ? 0 : 1) || (a.kd === 'mock' ? (a.grade < b.grade ? -1 : a.grade > b.grade ? 1 : b.yy * 100 + b.mm - a.yy * 100 - a.mm) : b.at - a.at); }

    var S = {};
    S.lec_omr_box = stf(function (d, a, me) {
      return { ok: true, rows: d.om.key.filter(function (k) { return k.kd !== 'test'; }).sort(ordK).map(function (k) {
        var qn = k.kd === 'mock' && Q[k.rk] ? Object.keys(Q[k.rk]).map(Number).sort(function (x, y) { return x - y; }) : [];
        return { id: k.id, kd: k.kd, rk: k.rk, g: k.grade, y: k.yy, m: k.mm, title: k.title, n: k.n, no1: k.no1, mins: k.mins, q: qn.length, qn: qn, au: k.kd === 'mock' && d.li.aud.some(function (y) { return y.st === 'ok' && y.grade === k.grade && y.yy === k.yy && y.mm === k.mm; }), by: k.by, mine: mineK(k, me) };
      }) };
    });
    S.lec_omr_key_get = stf(function (d, a, me) {
      var k = key(d, a.p_id);
      return k ? { ok: true, id: k.id, kd: k.kd, title: k.title, g: k.grade, no1: k.no1, n: k.n, ans: k.ans, ty: k.ty, p3: k.p3, mins: k.mins, used: used(d, k.id), mine: mineK(k, me) } : E('none');
    });
    function ansFix(x) {   /* 빈칸을 없애고 겹침과 차례를 바로잡음 · 틀리면 null */
      var t = x == null ? '' : String(x).replace(/\s/g, '');
      if (t === '' || t === '-' || t === '*') return t;
      return /^[1-5](,[1-5]){0,4}$/.test(t) ? t.split(',').sort().filter(function (v, i, z) { return !i || v !== z[i - 1]; }).join(',') : null;
    }
    function ansAll(a) { var o; if (!isArr(a) || a.length < 1 || a.length > 100) return null; o = a.map(ansFix); return inn(o, null) ? null : o; }
    var TYR = /^(L(0[1-9]|1[0-7])|R(0[1-9]|1[0-9]|2[0-4]))?$/;
    function tysAll(p, n) {   /* 묶음이거나 글자 하나(모두 같은 유형) */
      if (p == null) return fill(n, '');
      if (typeof p === 'string') return TYR.test(p) ? fill(n, p) : null;
      return isArr(p) && p.length === n && p.every(function (v) { return v == null || TYR.test(String(v)); }) ? p.map(function (v) { return v == null ? '' : String(v); }) : null;
    }
    function ints(p, lo, hi) { var o; if (!isArr(p) || p.length > 200) return null; o = p.map(function (v) { return num(v, lo, hi); }); return inn(o, null) ? null : o.sort(function (x, y) { return x - y; }).filter(function (v, i, z) { return !i || v !== z[i - 1]; }); }
    function txt(v) { return typeof v === 'string' ? H.trimWs(v.replace(/[\s\u0000-\u001f\u007f-\u009f]+/g, ' ')) : ''; }
    function titleOk(t) { return t.length >= 1 && t.length <= 60; }
    S.lec_omr_key_put = stf(function (d, a, me) {
      var p = a.p_d, k, g, x;
      if (!isObj(p)) return E('input', 'd');
      k = p.id ? key(d, p.id) : null; g = p.g !== undefined ? p.g : p.grade;
      if (p.id && !k) return E('none');
      if (k && !mineK(k, me)) return E('owner');
      x = k ? clone(k) : { id: H.uuid(), kd: null, rk: null, grade: null, yy: null, mm: null, title: '', no1: 1, n: 0, ans: [], ty: [], p3: [], mins: null, by: me.name, at: H.nowMs() };
      if (!k || (p.kd !== undefined && p.kd !== k.kd)) { if ((p.kd !== 'book' && p.kd !== 'own') || x.kd === 'mock') return E('input', 'kd'); x.kd = p.kd; }
      if (!k || p.title !== undefined) { x.title = txt(p.title); if (!titleOk(x.title)) return E('input', 'title'); }
      if (g !== undefined && x.kd !== 'mock') { if (g === null || g === '') x.grade = null; else if (/^[중고][1-3]$/.test(str(g))) x.grade = g; else return E('input', 'g'); }
      if (p.no1 !== undefined) { x.no1 = num(p.no1, 1, 9999); if (x.no1 === null) return E('input', 'no1'); }
      if (!k || p.ans !== undefined) { x.ans = ansAll(p.ans); if (!x.ans) return E('input', 'ans'); x.n = x.ans.length; }
      if (p.n !== undefined && num(p.n, 1, 100) !== x.n) return E('input', 'n');
      if (!k || p.ty !== undefined) { x.ty = tysAll(p.ty, x.n); if (!x.ty) return E('input', 'ty'); } else x.ty = x.ans.map(function (v, i) { return str(k.ty[i]); });
      if (p.p3 !== undefined) { x.p3 = p.p3 === null ? [] : ints(p.p3, x.no1, x.no1 + x.n - 1); if (!x.p3) return E('input', 'p3'); } else x.p3 = x.p3.filter(function (v) { return v >= x.no1 && v < x.no1 + x.n; });
      if (p.mins !== undefined) { x.mins = num(p.mins, 5, 180); if (x.mins === null && p.mins !== null) return E('input', 'mins'); }
      if (k && used(d, k.id) && (x.n !== k.n || x.no1 !== k.no1)) return E('used');
      if (k) d.om.key[d.om.key.indexOf(k)] = x; else d.om.key.push(x);
      return { ok: true, id: x.id };
    });
    S.lec_omr_key_del = stf(function (d, a, me) {
      var k = key(d, a.p_id);
      if (!k) return E('none');
      if (k.kd === 'mock') return E('mock');
      if (!mineK(k, me)) return E('owner');
      if (used(d, k.id)) return E('used');
      d.om.key = d.om.key.filter(function (x) { return x !== k; });
      return { ok: true };
    });
    function tried(d, id) { var i; for (i in d.om.tr) if (H.has(d.om.tr, i) && i.indexOf(id + '|') === 0) return true; return false; }
    S.lec_omr_put = stf(function (d, a, me) {
      var p = a.p_d, x, my = H.liMy(d), k, y;
      if (!isObj(p)) return E('input', 'd');
      x = p.id ? of(d.om.omr, p.id) : null;
      if (p.id && (!x || x.self)) return E('none');
      if (x && my && x.by !== me.name) return E('owner');
      y = x ? clone(x) : { id: H.uuid(), key: null, title: '', nos: null, mins: null, class_ids: [], posted_on: H.today(), due_on: null, hidden: false, by: me.name, at: H.nowMs() };
      k = key(d, p.key !== undefined ? p.key : y.key);
      if (!k || k.kd === 'test') return E('none', 'key');
      y.key = k.id;
      if (p.nos != null) { y.nos = ints(p.nos, k.no1, k.no1 + k.n - 1); if (!y.nos || !y.nos.length) return E('input', 'nos'); } else if (!x) y.nos = range(k.no1, k.no1 + k.n - 1);   /* 안 보내면 모두 */
      else if (!y.nos.every(function (n) { return n >= k.no1 && n < k.no1 + k.n; })) return E('input', 'nos');
      if (!x && (p.title == null || p.title === '')) y.title = k.title; else if (p.title !== undefined) { y.title = txt(p.title); if (!titleOk(y.title)) return E('input', 'title'); }
      if (p.mins !== undefined) { y.mins = num(p.mins, 5, 180); if (y.mins === null && p.mins !== null) return E('input', 'mins'); }
      if (!x || p.cls !== undefined) {
        if (!H.liCls(d, p.cls)) return E('input', 'cls');
        if (my && p.cls.some(function (c) { return !inn(my, c) && !(x && inn(x.class_ids, c)); })) return E('cls');
        y.class_ids = p.cls.slice();
      }
      if (p.on && p.on !== y.posted_on) { if (!H.liDay(p.on)) return E('input', 'on'); y.posted_on = p.on; }
      if (p.due !== undefined && p.due !== y.due_on) { if (p.due && !H.liDay(p.due)) return E('input', 'due'); y.due_on = p.due || null; }
      if (y.due_on && y.due_on < y.posted_on) return E('input', 'due');
      if (p.hidden !== undefined) y.hidden = on(p.hidden);
      if (x && tried(d, x.id) && (y.key !== x.key || y.nos.join() !== x.nos.join())) return E('tried');
      if (x) d.om.omr[d.om.omr.indexOf(x)] = y; else d.om.omr.push(y);
      return { ok: true, id: y.id };
    });
    function drop(m, id) { var i; for (i in m) if (H.has(m, i) && i.indexOf(id + '|') === 0) delete m[i]; }
    S.lec_omr_del = stf(function (d, a, me) {
      var x = of(d.om.omr, a.p_id);
      if (!x || x.self) return E('none');
      if (!H.sAdmin() && x.by !== me.name) return E('owner');
      d.om.omr = d.om.omr.filter(function (y) { return y !== x; });
      drop(d.om.tr, x.id); drop(d.om.chk, x.id);
      return { ok: true };
    });
    S.lec_omr_list = stf(function (d, a, me) {
      return { ok: true, today: H.today(), rows: d.om.omr.filter(function (x) { return !x.self && H.liSee(d, x); }).sort(H.liOrd).map(function (x) {
        var k = key(d, x.key), r = H.liIn(d, H.liKeep(d, x)), g = 0, t = 0;
        r.forEach(function (s) { var y = d.om.tr[tkey(x, s.skey)]; if (y) t += 1; if (y && y.graded_at) g += 1; });
        return { id: x.id, key: x.key, title: x.title, kd: k.kd, n: x.nos.length - skOf(k, x.nos).length, no: nosTx(x.nos), nos: x.nos, mins: x.mins, cls: x.class_ids, on: x.posted_on, due: x.due_on, hidden: x.hidden, t: t, d: g, all: r.length, by: x.by, mine: H.sAdmin() || x.by === me.name };
      }) };
    });
    S.lec_omr_staff = stf(function (d, a) {
      var o = of(d.om.omr, a.p_id), k, keep, rs, dist = {}, wr = [], cards = {}, geu = {}, rows, sk;
      if (!o || !H.liSee(d, o)) return E('none');
      k = key(d, o.key); keep = H.liKeep(d, o); rs = H.liIn(d, keep); sk = skOf(k, o.nos);
      o.nos.forEach(function (n) { dist[n] = [0, 0, 0, 0, 0, 0]; });
      rows = rs.map(function (s) {
        var t = d.om.tr[tkey(o, s.skey)] || null, r = resOf(d, o, k, t), c = d.om.chk[tkey(o, s.skey)] || null, z = { sid: s.skey, name: s.sname, cls: clsTx(d, s, keep), cid: keep.filter(function (c) { return inn(s.cls, c); }).sort(), s: stOf(t, r), clk: !!(t && t.clk), used: t ? flow(t) : 0, pz: t ? t.pz : 0, late: r ? r.late : null, at: t && t.graded_at || null, ok: r ? r.ok : null, n: o.nos.length - sk.length, p: pOf(o, t, sk), lok: r ? r.lok : null, lpt: r ? r.lpt : null, pt: r ? r.pt : null, gr: r ? r.gr : null, bad: r ? r.bad : [], left: r ? r.left : [], wy: r ? whyOf(o, k, t, r) : null, chk: null };
        if (c) { z.chk = chkMe(d, c); z.chk.pr = !!c.printed_at; }
        d.om.omr.forEach(function (x) {   /* SF1: 이 과제를 아직 안 냈거나, 스스로 푼 것이 먼저 채점됨 */
          var y = x.self && x.key === o.key && d.om.tr[tkey(x, s.skey)], q = y ? resOf(d, x, k, y) : null;
          if (q && (!r || y.graded_at < t.graded_at)) z.sf = { ok: q.ok, n: q.n, on: dayOf(y.graded_at) };
        });
        if (r) o.nos.forEach(function (n, i) { dist[n][t.pick[i]] += 1; });
        return z;
      }).sort(function (x, y) { x = x.cls + '\u0001' + x.name + '\u0001' + x.sid; y = y.cls + '\u0001' + y.name + '\u0001' + y.sid; return x < y ? -1 : x > y ? 1 : 0; });   /* 반 → 이름 */
      o.nos.forEach(function (n) { var m = rows.filter(function (z) { return inn(z.bad, n); }).length; if (m) wr.push([m, n]); });
      wr.sort(function (x, y) { return y[0] - x[0] || x[1] - y[1]; }).slice(0, 5).forEach(function (x) {
        var c = cardOf(k, x[1]), g;
        if (!c) return;
        cards[x[1]] = bare(c.j);
        /* 그 문항에 학생이 쓴 근거 [학생, 누른 문장 번호, 글] · 지금 정답으로 틀린 학생만 · rows 의 차례 */
        g = rows.map(function (z) { var t = d.om.tr[tkey(o, z.sid)], f = inn(z.bad, x[1]) && t.fix && t.fix[x[1]]; return f && typeof f.g === 'string' ? [z.sid, f.k == null ? null : f.k, f.g] : null; }).filter(function (z) { return z; });
        if (g.length) geu[x[1]] = g;
      });
      return { ok: true, today: H.today(), id: o.id, key: o.key, title: o.title, kd: k.kd, src: srcOf(k), nos: o.nos, no: nosTx(o.nos), hidden: o.hidden, by: o.by, mine: H.sAdmin() || o.by === H.me().name, ty: o.nos.map(function (n) { return tyOf(k, n); }), sk: sk, ans: o.nos.map(function (n) { return k.ans[n - k.no1]; }), mins: o.mins, due: o.due_on, on: o.posted_on, cls: o.class_ids, cards: cards, wr: geu, dist: dist, rows: rows };
    });
    /* ---------------------------------------------------------------- 학생 한 명(12-30): 까닭 · 유난히 약한 유형 · 틀린 어휘 · 새 지문 시험지
       서버의 lec__omr_who · vow · ex · pool 과 같은 규칙 · 다만 wk 와 ex 는 셈하지 않고 위 PAST 의 지은 값(없으면 null · {}) */
    var TYG = { i: ['R04', 'R13', 'R14'], f: ['R16', 'R17', 'R15'], g: ['R11', 'R12'], c: ['R03', 'R05', 'R06', 'R07', 'R18'], d: ['R08', 'R09', 'R10'] };
    function whoS(d, sid) {
      var sids = H.mySids(d), rs = H.roster(d), i;
      if (sids && sids.indexOf(sid) < 0) return { e: E('forbidden') };
      for (i = 0; i < rs.length; i += 1) if (rs[i].skey === sid) return { s: rs[i], cn: clsTx(d, rs[i], H.liMy(d) || rs[i].cls) };
      return { e: E('none') };
    }
    function tries(d, sid) {   /* 이 학생이 채점한 과제(새것부터) · 김하늘의 처음 자료 셋은 뺌(d.om.skip · 다시 풀면 셈) */
      var a = [];
      d.om.omr.forEach(function (o) {
        var t = d.om.tr[tkey(o, sid)], k = key(d, o.key), r = resOf(d, o, k, t);
        if (r && d.om.skip[tkey(o, sid)] !== t.graded_at) a.push({ o: o, t: t, k: k, r: r });
      });
      return a.sort(function (x, y) { return H.tms(y.t.graded_at) - H.tms(x.t.graded_at) || (x.o.id < y.o.id ? -1 : 1); });
    }
    function pastAt(x) { return H.pgts(Date.UTC(2026, x[0] - 1, x[1], 12, 0, 0)); }   /* 그 달 그날 밤 9시(서울) */
    function hasW(t, x) { return (' ' + t.toLowerCase().replace(/[^a-z0-9]+/g, ' ') + ' ').indexOf(' ' + x.toLowerCase().replace(/[^a-z0-9]+/g, ' ').replace(/^ | $/g, '') + ' ') >= 0; }
    function exOf(cs, no, x, fs) {   /* 지문에서 그 낱말(fs = 그 낱말의 꼴들)이 든 문장 · 빈칸이 뚫린 문장과 어휘 문항의 틀린 낱말이 든 문장은 뺌 · 없으면 빈 글 */
      var c = cs[no], q = c.ty === 'R19' ? cs[42] : /^R(12|20)$/.test(c.ty) ? c : null, bad = q ? q.j.m[q.a - 1][0] : -1, a;
      function has1(y) { return (fs || [x]).some(function (f) { return hasW(y, f); }); }
      a = c.j.s.filter(function (y, i) { return i !== bad && y.indexOf('__') < 0 && has1(y); }).concat((c.j.gv || []).filter(has1));
      return a[0] || '';
    }
    function vow(d, sid) {   /* 다시 풀 때 뜻을 틀린 어휘 [{w, m, ex, at: [자리 …]}] · 같은 낱말은 한 번 · 새것부터 · 백 개까지 · 만든 세트에 든 자리는 뺌(그 세트를 지우면 돌아옴) */
      var out = [], by = {}, no = {}, P = PAST[sid];
      d.om.made.forEach(function (m) { if (m.sid === sid && m.g === 'v' && of(d.set, m.set)) m.it.forEach(function (x) { no[x] = 1; }); });
      function add(cs, n, v, at) {
        var q = v[0].toLowerCase();
        at += '|' + q;
        if (no[at]) return;
        if (by[q]) { by[q].at.push(at); return; }
        by[q] = { w: v[0], m: v[1], ex: exOf(cs, n, v[0], v[4]), at: [at] };
        out.push(by[q]);
      }
      tries(d, sid).forEach(function (x) {
        x.o.nos.forEach(function (n) {
          var f = x.t.fix && x.t.fix[n], c = cardOf(x.k, n);
          if (f && c && tyOf(x.k, n) !== 'R11') missed(c.j, f).forEach(function (v) { add(Q[x.k.rk], n, v, x.o.id + '|' + n + '|' + ep(x.t.first_at)); });
        });
      });
      if (P) P.vo.split(' ').forEach(function (x) {
        var n = x.split(':')[0];
        x.split(':')[1].split(',').forEach(function (y) { add(CARD[0], n, CARD[0][n].j.v.filter(function (v) { return v[0] === y; })[0], 'past|' + n + '|0'); });
      });
      return out.slice(0, 100);
    }
    function pool(d, who1, g, n) {   /* 새 지문 시험지의 문항 [[rk, 번호] …] · 고르기만 하고 안 적음 */
      var sid = who1.skey, tys = TYG[g], last, a = [], tx = {}, T, used = {}, old = {}, P = PAST[sid], fresh;
      if (!tys) return [];
      last = d.om.made.filter(function (m) { return m.sid === sid && m.g === g && m.day === H.today(); })[0];
      if (last) return last.it;
      T = tries(d, sid).filter(function (x) { return x.k.kd === 'mock'; })[0];
      if (!T && !P) return [];
      T = T ? T.k.grade : '고1';
      d.om.omr.forEach(function (o) {   /* 이 학생 반에 낸 과제와 푼 과제의 문항 */
        var k = key(d, o.key);
        if (k && k.kd === 'mock' && (o.class_ids.some(function (c) { return inn(who1.cls, c); }) || d.om.tr[tkey(o, sid)])) o.nos.forEach(function (q) { used[k.rk + '|' + q] = 1; if (cardOf(k, q)) tx[cardOf(k, q).j.s[0]] = 1; });
      });
      Object.keys(d.om.chk).forEach(function (i) { if (i.slice(i.indexOf('|') + 1) === sid) d.om.chk[i].it.forEach(function (x) { used[x.rk + '|' + x.no] = 1; tx[Q[x.rk][x.no].j.s[0]] = 1; }); });
      d.om.made.forEach(function (m) { if (m.sid === sid && m.g !== 'v') m.it.forEach(function (x) { var i = x[0] + '|' + x[1]; if (!old[i] || old[i] < m.day) old[i] = m.day; tx[nqOf(d, x[0]).cs[x[1]].j.s[0]] = 1; }); });
      function put(rk, k, cs) {
        Object.keys(cs).forEach(function (q) {
          var c = cs[q], i = rk + '|' + q, t0 = c.j.s[0];
          if (!inn(tys, c.ty) || k.grade !== T || used[i] || (k.ans && (!ansOf(k, +q) || k.ans[q - k.no1] === '*')) || (tx[t0] && !old[i])) return;   /* tx = 같은 글을 나눠 쓰는 연습 자료에만 있는 줄 */
          tx[t0] = 1;
          a.push({ rk: rk, no: +q, ty: c.ty, day: old[i] || '', h: h5(sid + rk + q) });
        });
      }
      d.om.key.forEach(function (k) { if (k.kd === 'mock' && Q[k.rk]) put(k.rk, k, Q[k.rk]); });
      Object.keys(NQ).forEach(function (rk) { put(rk, NQ[rk], NQ[rk].cs); });
      fresh = a.filter(function (x) { return !x.day; });
      if (fresh.length) a = fresh;   /* 새것이 하나도 없을 때만 전에 뽑은 것(오래된 것부터) */
      function by(f) { return function (x, y) { var p = f(x), z = f(y), i; for (i = 0; i < p.length; i += 1) if (p[i] !== z[i]) return p[i] < z[i] ? -1 : 1; return 0; }; }
      tys.forEach(function (t) { a.filter(function (x) { return x.ty === t; }).sort(by(function (x) { return [x.day, x.h]; })).forEach(function (x, i) { x.i = i; }); });
      return a.sort(by(function (x) { return [x.day, x.i, tys.indexOf(x.ty)]; })).slice(0, n).sort(by(function (x) { return [x.ty, x.no, x.rk]; })).map(function (x) { return [x.rk, x.no]; });
    }
    function nqOf(d, rk) { return NQ[rk] ? { k: NQ[rk], cs: NQ[rk].cs } : { k: byRk(d, rk), cs: Q[rk] }; }
    S.lec_omr_stu = stf(function (d, a) {
      var W = whoS(d, a.p_sid), P, g = {}, ty = {}, list, it = 0, G, T, nw = null, x;
      if (W.e) return W.e;
      P = PAST[a.p_sid];
      function put(y, n, w1, z) {   /* c 그 유형의 틀린 문항이 막힌 곳 {막힌 곳: 수} */
        var q = grp(y);
        if (!q) return;
        if (!g[q]) g[q] = { g: q, n: 0, w: 0 };
        if (!ty[y]) ty[y] = { ty: y, n: 0, w: 0, c: {} };
        g[q].n += n; g[q].w += w1; ty[y].n += n; ty[y].w += w1;
        if (z) ty[y].c[z] = (ty[y].c[z] || 0) + 1;
      }
      list = tries(d, a.p_sid).map(function (x) {
        var u = whyOf(x.o, x.k, x.t, x.r), kn = [0, 0];   /* kn 틀린 독해 문항 [까닭을 아는 수, 모두] */
        x.o.nos.forEach(function (n) { var b = inn(x.r.bad, n), q = grp(tyOf(x.k, n)); if (ansOf(x.k, n)) put(tyOf(x.k, n), 1, b ? 1 : 0, b ? u[n] : null); if (b && q && q !== 'l') { kn[1] += 1; if (u[n]) kn[0] += 1; } });
        return { id: x.o.id, title: x.o.title, ok: x.r.ok, n: x.r.n, used: x.r.used, at: x.t.graded_at, w: x.r.bad.length, wy: u, kn: kn, m: x.k.kd === 'mock' ? x.k.mm : null, f: full(x.k, x.o), self: x.o.self ? true : undefined };
      });
      if (P) P.rd.forEach(function (x) {
        var a1 = x[3].split(' '), c = {}, kn = [0, 0];
        KEYS[0].ty.forEach(function (y) { put(y, 1, 0); });
        a1.forEach(function (y) { var n = parseInt(y, 10), z = y.slice(String(n).length); put(KEYS[0].ty[n - 1], 0, 1, z !== '-' ? z : null); if (z !== '-') c[n] = z; if (grp(KEYS[0].ty[n - 1]) !== 'l') { kn[1] += 1; if (z !== '-') kn[0] += 1; } });
        list.push({ id: '0a11d000-0300-4000-8000-' + ('000000000000' + x[0]).slice(-12), title: '2021년 ' + x[0] + '월 고1 모의고사', ok: 45 - a1.length, n: 45, used: x[2], at: pastAt(x), w: a1.length, wy: c, kn: kn, m: x[0], f: true });
      });
      list.sort(function (x, y) { return H.tms(y.at) - H.tms(x.at); });
      list.forEach(function (x) { it += x.n; });
      G = GORD.filter(function (x) { return g[x]; }).map(function (x) { return g[x]; });
      T = Object.keys(ty).sort().map(function (y) { return ty[y]; });
      /* 유난히 약한 묶음 먼저 · 그다음 많이 틀린 묶음 차례로 · 뽑을 것이 있는 첫 묶음 */
      (P && P.wk ? [P.wk] : []).concat(G.filter(function (x) { return x.w > 0; }).sort(function (x, y) { return y.w - x.w || GORD.indexOf(x.g) - GORD.indexOf(y.g); }).map(function (x) { return x.g; })).forEach(function (q) {
        if (nw || !TYG[q]) return;
        x = pool(d, W.s, q, 10).length;
        if (x) nw = { g: q, n: x };
      });
      return { ok: true, name: W.s.sname, cls: W.cn, n: list.length, it: it, g: G, ty: T, list: list, wk: P ? P.wk : null, ex: P ? clone(P.ex) : {}, vo: vow(d, a.p_sid).map(function (v) { return [v.w, v.m, v.ex]; }), vs: H.sAdmin(), nw: nw };
    });
    S.lec_omr_new = stf(function (d, a) {
      var W = whoS(d, a.p_sid), n = a.p_n == null ? 10 : a.p_n, it;
      if (W.e) return W.e;
      if (!TYG[a.p_g]) return E('input', 'g');
      if (!(n >= 1 && n <= 20)) return E('input', 'n');
      it = pool(d, W.s, a.p_g, n);
      if (!it.length) return E('none');
      if (!d.om.made.some(function (m) { return m.sid === a.p_sid && m.g === a.p_g && m.day === H.today(); })) d.om.made.push({ sid: a.p_sid, g: a.p_g, day: H.today(), it: it, set: null });
      it = it.map(function (x) { var y = nqOf(d, x[0]), c = y.cs[x[1]]; return { ty: c.ty, src: y.k.yy + '년 ' + y.k.mm + '월 ' + y.k.grade, no: x[1], f: x[1], a: y.k.ans ? ansOf(y.k, x[1]) : [c.a], q: bare(c.j) }; });
      return { ok: true, g: a.p_g, st: [{ sid: a.p_sid, name: W.s.sname, cls: W.cn, it: it, n: it.length }] };
    });
    S.lec_omr_vset = stf(function (d, a) {   /* 원장님만 · 그 학생에게만 보이는 어휘 세트 한 줄(보통 세트와 같은 칸) · 알림 없음 */
      var W = whoS(d, a.p_sid), V, id, now = H.pgts(H.nowMs()), items;
      if (W.e) return W.e;
      if (!H.sAdmin()) return E('forbidden');
      V = vow(d, a.p_sid);
      if (!V.length) return E('none');
      items = H.L().setKeys([], V.map(function (v, i) { var x = { n: String(i + 1), w: v.w, m: v.m }; if (v.ex) x.ex = v.ex; return x; }), 'voc', 0);
      id = H.uuid();
      d.set.push({ id: id, kind: 'voc', title: '틀린 어휘 ' + V.length + '개', class_ids: [], sids: [a.p_sid], fold: true, box_id: null, posted_on: H.today(), hidden: false, items: items, n: V.length, pick: [],
        test_n: null, rec_n: null, pass_pc: null, ans_t: 2, rx: null, made_by: 'Benjamin', created_at: now, updated_at: now, k_hi: V.length });
      d.om.made.push({ sid: a.p_sid, g: 'v', day: H.today(), it: V.reduce(function (p, v) { return p.concat(v.at); }, []), set: id });
      return { ok: true, id: id, n: V.length, title: '틀린 어휘 ' + V.length + '개' };
    });
    S.lec_omr_sheet = stf(function (d, a) {
      var o = of(d.om.omr, a.p_id), k, keep, kind = a.p_kind == null ? 'chk' : a.p_kind, now = H.pgts(H.nowMs()), items = [];
      if (kind !== 'chk' && kind !== 'err') return E('input', 'kind');
      if (!isArr(a.p_sids) || a.p_sids.length < 1 || a.p_sids.length > 300) return E('input', 'sids');
      if (!o || !H.liSee(d, o)) return E('none');
      k = key(d, o.key); keep = H.liKeep(d, o);
      H.liIn(d, keep).filter(function (s) { return inn(a.p_sids, s.skey); }).sort(function (x, y) { return a.p_sids.indexOf(x.skey) - a.p_sids.indexOf(y.skey); }).forEach(function (s) {   /* 보낸 차례대로 */
        var t = d.om.tr[tkey(o, s.skey)], c = d.om.chk[tkey(o, s.skey)] || null, r = resOf(d, o, k, t), it = [], rest, vo, one;
        if (!r) return;
        if (kind === 'chk') {
          if (!c) { c = chkMade(d, o, k, s.skey, s.cls, r.bad, t.graded_at); if (c) d.om.chk[tkey(o, s.skey)] = c; }   /* 채점할 때 못 만들었으면 다시 만들어 봄 */
          if (c) { vo = voNow(d, o, k, s.skey, c); if (!c.printed_at) c.printed_at = now; it = c.it.map(function (x) { return { ty: Q[x.rk][x.no].ty, src: srcOf(byRk(d, x.rk)), no: x.no, f: x.f, a: ansOf(byRk(d, x.rk), x.no), q: bare(Q[x.rk][x.no].j) }; }); }
        } else r.bad.forEach(function (n) { var q = cardOf(k, n); if (q) it.push({ ty: tyOf(k, n), src: srcOf(k), no: n, f: n, a: ansOf(k, n), q: bare(q.j) }); });
        rest = r.bad.filter(function (n) { return !it.some(function (x) { return x.f === n; }); });
        vo = kind === 'chk' ? vo || [] : voMade(d, o, k, s.skey, t);
        /* vs · va = 앱의 vo · va 와 값도 차례도 같음(종이의 정답 자리가 앱과 어긋나지 않게) · 확인 시험지에만 */
        one = kind === 'chk' ? { vs: vo.map(function (x) { return [x[0], x[1]]; }), va: vo.map(function (x) { return x[2]; }) } : {};
        vo = vo.map(function (x) { return [x[0], x[1][x[2] - 1]].concat(x[1].filter(function (y, i) { return i !== x[2] - 1; })); });
        one.sid = s.skey; one.name = s.sname; one.cls = clsTx(d, s, keep); one.it = it; one.rest = rest; one.vo = vo;
        items.push(one);
      });
      return { ok: true, title: o.title, kind: kind, items: items };
    });
    S.lec_omr_redo = stf(function (d, a) {
      var o = of(d.om.omr, a.p_id), keep;
      if (!o || !H.liSee(d, o)) return E('none');
      keep = H.liKeep(d, o);
      if (!H.liIn(d, keep).some(function (s) { return s.skey === a.p_sid; })) return E('none');
      if (!d.om.tr[tkey(o, a.p_sid)]) return E('none');
      delete d.om.tr[tkey(o, a.p_sid)]; delete d.om.chk[tkey(o, a.p_sid)];
      return { ok: true };
    });

    /* ================================================================ 연습 자료 */
    var HN = 's1001|김하늘', BD = 's1002|이바다', PG = 's1003|박구름', SB = 's1004|최새봄', GW = 's2001|한겨울', GR = 's2002|윤가람', SE = 's1005|서은별';
    function ensure(d) {
      var m, D = 86400000;
      if (d.om && d.om.made && (d.om.self || '') === SELF && (d.om.oas !== false) === OAS) return false;   /* made 가 없는 것 = 12-30 앞 판이 남긴 연습 자료 → 새로 채움 · SF1: oself 가 달라져도 */
      d.om = m = { key: clone(KEYS), omr: [], tr: {}, chk: {}, made: [], skip: {} };
      if (SELF) {   /* 열쇠마다 늘 열려 있는 줄 하나 */
        m.self = SELF; m.oas = OAS;
        m.key.push(clone(TKEY));
        m.key.forEach(function (k, i) { if (k.kd === 'mock' || k.kd === 'test') m.omr.push({ id: oid(100 + i), key: k.id, title: k.title, nos: k.kd === 'test' ? TNOS.slice() : range(k.no1, k.no1 + k.n - 1), mins: k.kd === 'test' ? null : k.mins || 70, class_ids: [], posted_on: H.dayStr(-30), due_on: null, hidden: false, by: '', at: 0, self: true }); });
        if (!OAS) return true;
      }
      function add(n, kn, title, nos, mins, cls, on, due, by) { m.omr.push({ id: oid(n), key: kid(kn), title: title, nos: nos, mins: mins, class_ids: cls, posted_on: H.dayStr(on), due_on: due == null ? null : H.dayStr(due), hidden: false, by: by, at: 10 - n }); }
      add(1, 1, '2026년 10월 고1 모의고사', range(1, 45), 70, ['c-g1a'], 0, 6, 'Benjamin');
      add(2, 2, '2026년 9월 고1 모의고사 독해', range(18, 45), 48, ['c-g1a'], -1, 2, 'Benjamin');
      add(3, 3, '2025년 9월 고1 모의고사', range(1, 45), 70, ['c-g1a', 'c-g2b'], -6, -2, 'Benjamin');
      add(4, 11, '빈칸 연습 문제집 1회', range(1, 20), null, ['c-g1a'], -10, null, 'Joey');
      add(5, 4, '2024년 9월 고1 모의고사', range(1, 45), 70, ['c-g1a'], -15, -7, 'Benjamin');
      add(6, 12, '구문 확인 자료', range(101, 110), null, ['c-g2b'], -2, 5, 'Dana');
      /* bad {번호: 고른 답 · 0 비움} · fp {번호: 처음 고른 답} · slow {번호: 더 쓴 초} · late {번호: 시간이 끝났을 때의 답}
         fix {번호: [다시 고른 답 · 'a' 맞음, 둘째 누르기, '눌러 본 어휘 …', [어휘 둘], 문장 뜻]} · 'all' = 모두 맞게 · geu {번호: 쓴 근거} */
      function mk(n, sid, x) {
        var o = of(m.omr, oid(n)), k = of(m.key, o.key), t = tryNew(o.nos.length), g = H.nowMs() - x.ago, slow = x.slow || {}, st = x.used * 0.95, cu = 0, r, cls;
        o.nos.forEach(function (q) { st -= slow[q] || 0; });
        o.nos.forEach(function (q, i) {
          var a = ansOf(k, q);
          t.pick[i] = x.bad && H.has(x.bad, q) ? x.bad[q] : x.upto && q > x.upto ? 0 : a ? a[0] : 0;
          t.fp[i] = x.fp && x.fp[q] || t.pick[i];
          cu += st / o.nos.length + (slow[q] || 0);
          if (x.clk && t.pick[i]) t.at[i] = x.late && H.has(x.late, q) ? x.lim + 30 * (1 + i % 12) : Math.min(x.lim || 14400, Math.round(cu));
          if (x.late && H.has(x.late, q)) t.lp[i] = x.late[q];
        });
        (x.flag || []).forEach(function (q) { t.flag[o.nos.indexOf(q)] = 1; });
        t.clk = !!x.clk; t.pz = x.pz || 0;
        t.first_at = H.pgts(g - x.used * 1000); t.last_at = H.pgts(g);
        m.tr[tkey(o, sid)] = t;
        if (x.open) { t.run_at = t.first_at; return; }
        t.used = x.clk ? x.used : 0; t.graded_at = H.pgts(g);
        r = resOf(d, o, k, t);
        r.bad.forEach(function (q) {
          var f = x.fix === 'all' ? ['a', 1] : x.fix && x.fix[q] || (x.rest ? ['a', 1] : null), c = cardOf(k, q), y;
          if (!f) return;
          y = t.fix[q] = fixPut(k, q, { p: f[0] === 'a' ? ansOf(k, q)[0] : f[0], e: c && c.ty !== 'R11' ? f[1] : null, k: c && c.j.k && f[1] ? c.j.k[0] : null, l: f[2] ? f[2].split(' ') : [] });
          if (c) stpPut(k, q, y, c.ty === 'R11' ? { v: f[3] || [1, 1] } : { w: f[3] || c.j.kv.map(function () { return 0; }), m: f[4] || 0 });
          if (y.n) stpPut(k, q, y, { g: x.geu && x.geu[q] || '', k: c.j.k[0] });
        });
        if (!resOf(d, o, k, t).left.length) t.done_at = H.pgts(g + 1800000);
        cls = H.roster(d).filter(function (s) { return s.skey === sid; })[0];
        r = cls && chkMade(d, o, k, sid, cls.cls, r.bad, t.graded_at);
        if (r) m.chk[tkey(o, sid)] = r;
      }
      /* 김하늘 */
      mk(5, HN, { ago: 8 * D, clk: 1, used: 4080, lim: 4200, bad: { 18: 4, 19: 5, 22: 3, 23: 4, 26: 2, 30: 1, 41: 5, 42: 2 },
        fix: { 18: ['a', 0, '', [2, 0]], 19: ['a', 1], 22: [3, 0], 23: ['a', 0, '', [0, 1]], 26: ['a', 0, '', [0, 0], 1], 30: ['a', 0], 41: ['a', 1, '*hallway'], 42: ['a', 0, 'constant interruption formal increase therefore'] }, geu: { 22: '함께 이야기하면 더 깊이 이해한다고 바로 말해서' } });
      mk(4, HN, { ago: 7 * D, used: 0, bad: { 4: 1, 9: 0, 16: 5 }, fix: 'all' });
      mk(3, HN, { ago: 3 * D, clk: 1, used: 4620, lim: 4200, pz: 1, late: { 34: 0, 43: 0, 44: 5, 45: 0 }, bad: { 8: 0, 21: 1, 24: 4, 29: 2, 31: 0, 33: 2, 35: 2, 36: 4, 38: 5, 40: 3 }, flag: [21, 31, 36], fix: { 8: ['a', null], 21: ['a', 0] }, geu: { 21: 'By showing 뒤에 부엌 문을 연다는 말의 뜻이 나와서' } });
      mk(2, HN, { ago: 0, clk: 1, open: 1, used: 750, lim: 2880, upto: 24, flag: [21, 23] });
      /* 선생님 쪽: 채점 여섯(위 김하늘까지) · 푸는 중 하나 · 안 한 학생 둘(정단비 · 강노을) */
      mk(3, BD, { ago: 2.5 * D, clk: 1, used: 4140, lim: 4200, bad: { 3: 2, 12: 4, 20: 1, 21: 1, 23: 5, 24: 2, 31: 4, 32: 2, 33: 2, 36: 4, 38: 2, 40: 3, 41: 4 }, fp: { 38: 3 }, rest: 1,
        fix: { 20: ['a', 0], 21: [1, 1], 23: ['a', 0, '', [0, 1]], 24: ['a', 1], 31: [4, 0, '', [0, 0], 2], 32: [2, 1], 36: ['a', 0], 40: ['a', 0, 'puzzle confusion measure talent tend'] }, geu: { 21: '모르는 말이라 앞뒤를 읽고 골랐어요', 32: '지도 만드는 사람이 나머지를 뺀다고 해서' } });
      mk(3, SB, { ago: 1 * D, clk: 1, used: 5220, lim: 4200, pz: 2, slow: { 31: 420, 36: 380 }, late: { 39: 0, 41: 0, 42: 0, 43: 0, 44: 0, 45: 0 }, bad: { 21: 1, 29: 1, 31: 4, 34: 0, 36: 1, 37: 0, 38: 0, 40: 0 }, rest: 1,
        fix: { 21: ['a', 0], 29: ['a', null, '', [1, 0]], 31: [5, 1] }, geu: { 21: '앞의 말을 쉬운 말로 다시 풀어 줘서', 31: '둘째 모둠만 꼭 넣을 것이 있었는데 더 빨리 끝내서' } });
      mk(3, GW, { ago: 3.2 * D, clk: 1, used: 3960, lim: 4200, bad: { 29: 2, 31: 4 }, fix: 'all' });
      mk(3, GR, { ago: 2.2 * D, used: 0, bad: { 1: 2, 5: 1, 8: 2, 11: 5, 15: 1, 19: 1, 21: 2, 22: 3, 25: 1, 28: 2, 29: 2, 30: 5, 31: 1, 32: 1, 33: 2, 35: 2, 36: 4, 39: 4, 40: 5, 42: 5 } });
      mk(3, SE, { ago: 4 * D, clk: 1, used: 4200, lim: 4200, bad: {} });
      mk(3, PG, { ago: 0, clk: 1, open: 1, used: 1500, lim: 4200, upto: 20 });
      m.chk[tkey(of(m.omr, oid(3)), BD)].printed_at = H.pgts(H.nowMs() - D);   /* 선생님이 먼저 뽑아 준 것 → 벌써 냄 */
      (function (c) {
        voFix(d, of(m.omr, oid(3)), of(m.key, kid(3)), BD, c);
        c.pick = c.it.map(function (x, i) { var a = ansOf(byRk(d, x.rk), x.no)[0]; return i % 4 === 3 ? a % 5 + 1 : a; });
        c.vp = c.vo.map(function (x, i) { return i % 5 === 4 ? x[2] % 3 + 1 : x[2]; });
        c.first_at = H.pgts(H.nowMs() - 0.6 * D); c.last_at = c.graded_at = H.pgts(H.nowMs() - 0.58 * D);
      }(m.chk[tkey(of(m.omr, oid(3)), BD)]));
      [3, 4, 5].forEach(function (n) { m.skip[oid(n) + '|' + HN] = m.tr[oid(n) + '|' + HN].graded_at; });   /* 김하늘의 학생 창 = 지난 여섯 회차만(PAST) · 이 셋은 학생 앱 시험용 */
      return true;
    }

    /* 듣기 파일: 열린 OMR 과제의 회차면 소리(a)와 문항 그림(q) · 해설 그림(x = 번호)은 그 과제를 채점한 뒤, 고른 번호만, 틀린 번호는 다시 고른 뒤 */
    function audOk(d, aud, cls, sid, x) {
      return !!d.om && d.om.omr.some(function (o) {
        var k = key(d, o.key), u = may(d, o, sid, cls) && audOf(d, k, o.nos), r;
        if (!u || u.id !== aud) return false;
        if (!x) return true;
        r = resOf(d, o, k, d.om.tr[tkey(o, sid)]);
        return !!r && inn(o.nos, x) && !inn(r.left, x);
      });
    }

    /* «학생으로 보기 · 해 보기»의 연습 상태: omr = 답 · chk = 확인 시험(줄마다 omr = 과제 id) · 없는 과제의 줄은 말없이 뺌 */
    function tryPut(d, who1, st) {
      ['omr', 'chk'].forEach(function (c) {
        (st[c] || []).forEach(function (x) {
          var o = of(d.om.omr, x.omr), y;
          if (!o || !may(d, o, who1.skey, who1.cls)) return;
          y = clone(x); delete y.omr;
          d.om[c === 'omr' ? 'tr' : 'chk'][tkey(o, who1.skey)] = y;
        });
      });
    }
    function tryGet(d, d0, sid, put) {
      ['omr', 'chk'].forEach(function (c) {
        var m = d.om[c === 'omr' ? 'tr' : 'chk'], m0 = d0.om[c === 'omr' ? 'tr' : 'chk'], a = [], i, x;
        for (i in m) {
          if (!H.has(m, i) || i.slice(i.indexOf('|') + 1) !== sid || JSON.stringify(m[i]) === JSON.stringify(m0[i])) continue;
          x = clone(m[i]); x.omr = i.slice(0, i.indexOf('|')); a.push(x);
        }
        put(c, a);
      });
    }

    function aud(d, id) { return d.om && SELF && TAU.id === id ? TAU : null; }   /* 시험의 듣기 소리 = 선생님의 «듣기» 보관함에는 없는 것 */
    function shift(d, f) { var r = f(d); H.save(d); return r; }
    var OUT = {
      ensure: ensure, more: more, audOk: audOk, aud: aud, stKeys: ['omr', 'chk'], tryPut: tryPut, tryGet: tryGet,
      stu: { lec_omr_open: lec_omr_open, lec_omr_save: lec_omr_save, lec_omr_chk_open: lec_omr_chk_open, lec_omr_chk_save: lec_omr_chk_save },
      staff: S,
      sig: {
        lec_omr_open: { p_key: 'text', p_id: 'uuid' }, lec_omr_save: { p_key: 'text', p_id: 'uuid', p_d: 'json' }, lec_omr_chk_open: { p_key: 'text', p_id: 'uuid' }, lec_omr_chk_save: { p_key: 'text', p_id: 'uuid', p_d: 'json' },
        lec_omr_box: {}, lec_omr_key_get: { p_id: 'uuid' }, lec_omr_key_put: { p_d: 'json' }, lec_omr_key_del: { p_id: 'uuid' }, lec_omr_put: { p_d: 'json' }, lec_omr_del: { p_id: 'uuid' }, lec_omr_list: {},
        lec_omr_staff: { p_id: 'uuid' }, lec_omr_stu: { p_sid: 'text' }, lec_omr_new: { p_sid: 'text', p_g: 'text', p_n: 'int?' }, lec_omr_vset: { p_sid: 'text' }, lec_omr_sheet: { p_id: 'uuid', p_sids: 'json', p_kind: 'text?' }, lec_omr_redo: { p_id: 'uuid', p_sid: 'text' }
      },
      api: {
        ids: { O1: oid(1), O2: oid(2), O3: oid(3), O4: oid(4), O5: oid(5), O6: oid(6), K1: kid(1), K2: kid(2), K3: kid(3), K4: kid(4), K5: kid(5), K6: kid(6), BOOK: kid(11), OWN: kid(12), FREE: kid(13) },
        Q: Q, NQ: NQ, keys: KEYS, md5: h5,
        /* 시험 손잡이: 시계를 초만큼 앞서 시작한 것으로 · 확인 시험 날짜를 날만큼 당김 */
        back: function (id, sid, s) { return shift(H.load(), function (d) { var t = d.om.tr[id + '|' + sid]; if (!t) return false; if (t.first_at) t.first_at = H.pgts(H.tms(t.first_at) - s * 1000); if (t.run_at) t.run_at = H.pgts(H.tms(t.run_at) - s * 1000); return true; }); },
        why: { stuck: stuck, pace: paceOf, slip: slipOf, all: whyOf, res: resOf, fix: fixPut, stp: stpPut, tryNew: tryNew },
        age: function (id, sid, n) { return shift(H.load(), function (d) { var c = d.om.chk[id + '|' + sid]; if (!c) return false; c.open_on = H.L().addDays(c.open_on, -n); return true; }); },
        /* SF1: T 종이 없는 시험 카드 · tid 그 줄의 id · sid(회차 1~6) 스스로 풀기 줄의 id · ans(과제 id) = {번호: 정답} */
        T: TQ, tid: oid(100 + KEYS.length), sid: function (n) { return oid(99 + n); },
        ans: function (id) { var d = H.load(), o = of(d.om.omr, id), k = key(d, o.key), r = {}; o.nos.forEach(function (n) { r[n] = (ansOf(k, n) || [0])[0]; }); return r; }
      }
    };
    if (SELF && !NOFN) { OUT.stu.lec_omr_self = lec_omr_self; OUT.sig.lec_omr_self = { p_key: 'text' }; }
    return OUT;
  };
}(window));
