(function(){
  const B=window.XUEBA_QUESTION_BANK,out=[];
  const add=(id,unit,tag,level,q,options,a,ex,extra)=>out.push(B.make("english",`v2-english-${id}`,4,unit,tag,level,"single",q,options,a,ex,{courseType:"core",...extra}));
  const four=(a,b,c,d)=>[a,b,c,d];
  const meaningChoices={
    apple:"香蕉 梨子 葡萄",book:"尺子 书包 铅笔",school:"公园 商店 医院",family:"朋友 同学 老师",sunny:"多云的 下雨的 有风的",run:"跳 走 游泳",happy:"伤心的 生气的 累的",water:"牛奶 果汁 茶",friend:"父亲 兄弟 老师",teacher:"医生 农民 厨师",cat:"狗 兔子 老虎",dog:"猪 熊 鸭子",red:"蓝色的 黄色的 绿色的",big:"小的 长的 短的",small:"大的 高的 长的",eat:"喝 闻 看",drink:"吃 唱 跑",house:"花园 街道 书桌",mother:"爸爸 姐姐 奶奶",one:"二 三 四"
  };
  const oppositeChoices={sad:"glad hungry tired",small:"round tall heavy",cold:"warm dry wet",slow:"quick long high",new:"thin thick heavy",closed:"wide tall clean",down:"left right near",short:"high thin strong",night:"morning noon afternoon",difficult:"simple useful clear"};
  // 原中译英与基础词卡重复，改为带中文线索的短句，保留题号与目标词。
  const scenes={
    apple:["I eat an ___.","我吃一个苹果。","egg orange ice-cream"],
    book:["I read a ___.","我读一本书。","story letter poem"],
    school:["I go to ___.","我去上学。","bed work sleep"],
    family:["This is my ___.","这是我的家人。","friend class team"],
    sunny:["It is ___ today.","今天阳光明媚。","rainy windy cloudy"],
    run:["I can ___ fast.","我能跑得很快。","swim read write"],
    happy:["I feel ___.","我很开心。","sad tired cold"],
    water:["I drink ___.","我喝水。","milk juice tea"],
    friend:["This is my ___.","这是我的朋友。","sister brother teacher"],
    teacher:["This is my ___.","这是我的老师。","mother father friend"],
    cat:["I see a ___.","我看见一只猫。","dog pig duck"],
    dog:["I see a ___.","我看见一只狗。","cat rabbit bird"],
    red:["My bag is ___.","我的书包是红色的。","blue yellow green"],
    big:["The box is ___.","这个箱子很大。","small red new"],
    eat:["I ___ rice.","我吃米饭。","cook like buy"]
  };
  const examples=["I eat an apple. 我吃一个苹果。","Open your book. 打开你的书。","We walk to school. 我们步行去学校。","I love my family. 我爱我的家人。","It is sunny today. 今天天气晴朗。","I run every day. 我每天跑步。","I am happy. 我很开心。","Drink some water. 喝点水。","She is my friend. 她是我的朋友。","He is our teacher. 他是我们的老师。","The cat likes fish. 这只猫喜欢鱼。","The dog can swim. 这只狗会游泳。","My hat is red. 我的帽子是红色的。","It is a big box. 这是个大箱子。","I have a small bag. 我有一个小包。","We eat rice. 我们吃米饭。","I drink milk. 我喝牛奶。","This is my house. 这是我的房子。","My mother is here. 我妈妈在这里。","I have one pen. 我有一支钢笔。"];
  const meanings=[
    ["apple","苹果"],["book","书"],["school","学校"],["family","家庭"],["sunny","晴朗的"],["run","跑"],["happy","开心的"],["water","水"],["friend","朋友"],["teacher","老师"],
    ["cat","猫"],["dog","狗"],["red","红色的"],["big","大的"],["small","小的"],["eat","吃"],["drink","喝"],["house","房子"],["mother","妈妈"],["one","一"]
  ];
  meanings.forEach(([w,cn],i)=>add(`meaning-${i+1}`,"基础词汇","词义",2,`What does “${w}” mean?`,[cn,...meaningChoices[w].split(" ")],cn,`${w} 的意思是“${cn}”。${examples[i]}`));
  const translations=[["苹果","apple"],["书","book"],["学校","school"],["家庭","family"],["晴朗的","sunny"],["跑","run"],["开心的","happy"],["水","water"],["朋友","friend"],["老师","teacher"],["猫","cat"],["狗","dog"],["红色的","red"],["大的","big"],["吃","eat"]];
  translations.forEach(([,en],i)=>{
    const [line,zh,other]=scenes[en];
    add(`translate-${i+1}`,"基础词汇","选词填空",2,zh+" 选词填空："+line,[en,...other.split(" ")],en,line.replace("___",en)+" "+zh);
  });
  const spellings=[["teacher","techer","teachar","teatcher"],["school","schol","scool","schoole"],["family","famly","familiy","famely"],["friend","freind","frend","friand"],["happy","hapy","happie","happey"],["water","watter","wator","weter"],["apple","aple","appel","appll"],["house","hause","hous","howse"],["mother","mather","mothar","moter"],["schoolbag","shoolbag","schoolbeg","scoolbag"],["morning","mornning","morining","mornig"],["yellow","yallow","yelllow","yelow"],["orange","orenge","orrange","orengee"],["window","windoe","windo","windaw"],["garden","gardan","gardin","gorden"]];
  const spellingClues=["老师","学校","家庭","朋友","开心的","水","苹果","房子","妈妈","书包","早晨","黄色的","橙子","窗户","花园"];
  spellings.forEach(([ans,...wrong],i)=>add(`spelling-${i+1}`,"基础词汇","拼写",2,`“${spellingClues[i]}”对应的英文单词，哪种拼写正确？`,four(ans,...wrong),ans,`“${spellingClues[i]}”对应 ${ans}，注意字母的顺序。`));
  const opposites=[["happy","sad"],["big","small"],["hot","cold"],["fast","slow"],["old","new"],["open","closed"],["up","down"],["tall","short"],["day","night"],["easy","difficult"]];
  const contrasts=["开心和难过","大和小","热和冷","快和慢","旧和新。形容年龄时，old 和 young 相对","开着和关着","向上和向下","高和矮","白天和夜晚","容易和困难"];
  opposites.forEach(([w,ans],i)=>add(`opposite-${i+1}`,"基础词汇","反义词",3,w==="old"?'What is the opposite of “old” when describing a book?':`What is the opposite of “${w}”?`,[ans,...oppositeChoices[ans].split(" ")],ans,`${w} 和 ${ans} 在这里分别表示${contrasts[i]}。`));
  const sentences=[["I am happy.","I happy am.","I am happily.","Am I happy."],["This is a book.","This are a book.","This is book.","These is a book."],["I have an apple.","I has an apple.","I have a apple.","I am an apple."],["She is my teacher.","She are my teacher.","She my teacher is.","She is teacher my."],["They play football.","They plays football.","They playing football.","They is play football."],["He likes milk.","He like milk.","He liking milk.","He is like milk."],["We are students.","We is students.","We am students.","We students are."],["There is a cat.","There are a cat.","There is cat.","There be a cat."],["Can you swim?","Can you swims?","Do you can swim?","Can swim you?"],["My name is Amy.","My name are Amy.","My name Amy is.","I name is Amy."],["The dogs are big.","The dogs is big.","The dog are big.","The dogs big are."],["She can dance.","She can dances.","She cans dance.","She is can dance."],["It is sunny.","It are sunny.","It sunny is.","It is sun."],["I like red apples.","I likes red apples.","I like reds apples.","I am like red apples."],["Open your book.","Opens your book.","Open you book.","Opening your book."]];
  const sentenceClues=["我很开心","这是一本书","我有一个苹果","她是我的老师","他们踢足球","他喜欢牛奶","我们是学生","那里有一只猫","你会游泳吗","我的名字是艾米","这些狗很大","她会跳舞","天气晴朗","我喜欢红苹果","打开你的书"];
  const grammar=[
    "I 和 am 搭配，happy 放在 am 后面表示心情。","This 指一本书，用 is。book 是可数名词，这里要加 a。","I 后用 have，apple 以元音音素开头，用 an。",
    "She 表示她，后面用 is，my teacher 表示我的老师。","They 指他们，一般现在时用动词原形 play。","He 是第三人称单数，一般现在时 like 要变成 likes。",
    "We 表示我们，搭配 are。student 也要用复数 students。","一只猫是 a cat，表示有一只猫用 There is a cat。","can 提到句首表示提问，后面用 swim 的原形。",
    "主语是单数的 My name，后面用 is。","dogs 表示多只狗，后面用 are。","can 后接动词原形 dance，不加 s。",
    "描述天气可以用 It is 加形容词，sunny 表示晴朗的。","I 后用 like，red 修饰苹果，复数标记加在 apple 上。","请别人做一件事时，句子可以直接用动词原形 Open 开头。"
  ];
  sentences.forEach(([ans,...wrong],i)=>add(`sentence-${i+1}`,"句型","句型判断",3,`哪句英语正确表达“${sentenceClues[i]}”？`,four(ans,...wrong),ans,`${ans} ${grammar[i]}`));
  const fills=[["I ___ a book.","have",["has","am","are"]],["She ___ happy.","is",["are","am","be"]],["They ___ football.","play",["plays","playing","is play"]],["I ___ run.","can",["am","is","has"]],["He ___ a dog.","has",["have","is","are"]],["We ___ friends.","are",["is","am","be"]],["The sun is ___.","bright",["run","book","teacher"]],["Please ___ water.","drink",["drinks","drinking","is"]],["I ___ apples.","like",["likes","am","has"]],["___ is your name?","What",["Where","Who","How"]]];
  const contexts=[
    ["我有一本书。","这里表示拥有，主语 I 搭配 have。"],["她很高兴。","主语是 She，用 is 连接表示心情的 happy。"],
    ["他们踢足球。","They 后面用动词原形 play。"],["我会跑步。","can 表示有能力做某事，后面接动词原形 run。"],
    ["他有一只狗。","表示拥有时，He 后面用 has。"],["我们是朋友。","主语 We 表示多人，搭配 are。"],
    ["太阳很明亮。","bright 表示明亮的，放在 is 后面描述太阳。"],["请喝水。","用 Please 提出请求，后面接动词原形 drink。"],
    ["我喜欢苹果。","I 后面用 like，apples 表示苹果这一类水果。"],["你叫什么名字？","问名字用 What。Where 用来问地点。"]
  ];
  fills.forEach(([q,ans,wrong],i)=>{
    const [hint,why]=contexts[i];
    add(`fill-${i+1}`,"句型","句子补全",3,hint+" "+q,[ans,...(i===6?["dark","cold","quiet"]:wrong)],ans,q.replace("___",ans)+" "+why);
  });
  const passages=[
    ["Tom has a red ball. He plays with it after school.",[["What color is the ball?","Red.",["Blue.","Green.","Black."]],["When does Tom play?","After school.",["At breakfast.","At night.","Before school."]],["What does Tom have?","A ball.",["A book.","A dog.","A bike."]]]],
    ["Mary is in the garden. She sees two small birds and gives them some water.",[["Where is Mary?","In the garden.",["In the classroom.","In the shop.","On the bus."]],["How many birds does she see?","Two.",["One.","Three.","Four."]],["What does Mary give the birds?","Some water.",["Some apples.","A book.","A ball."]]]],
    ["Ben gets up at seven. He eats bread and goes to school with his sister.",[["What time does Ben get up?","At seven.",["At six.","At eight.","At nine."]],["What does Ben eat?","Bread.",["Rice.","An apple.","A cake."]],["Who goes to school with Ben?","His sister.",["His teacher.","His friend.","His mother."]]]],
    ["The sun is bright today. Lucy wears a hat and drinks water when she goes outside.",[["How is the sun today?","Bright.",["Cold.","Dark.","Small."]],["What does Lucy wear?","A hat.",["A coat.","A scarf.","Glasses."]],["What does she drink?","Water.",["Milk.","Juice.","Tea."]]]],
    ["Sam has a little dog named Max. Max likes to run in the park and sleep beside Sam's chair.",[["What is the dog's name?","Max.",["Sam.","Tom.","Ben."]],["Where does Max run?","In the park.",["At school.","In the kitchen.","On the bus."]],["Where does Max sleep?","Beside Sam's chair.",["Under a tree.","In a box.","On a bed."]]]]
  ];
  passages.forEach(([text,qs],pi)=>qs.forEach(([q,ans,wrong],qi)=>add(`reading-${pi+1}-${qi+1}`,"英语阅读","阅读理解",3,q,four(ans,...wrong),ans,`短文原文：${text} 题目答案可以在原文中找到。`,{text,passageId:`english-passage-${pi+1}`})));
  B.register("english",out);
})();
