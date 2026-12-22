# block-headway · قدرة الخط

<div dir="rtl">

**كم قطار في الساعة يستحمل خط سكة حديد؟ القدرة بتتحدد بمسافة الفرملة وطول البلوك وزمن الوقوف في المحطة، ومش بترتفع مع السرعة على طول.**

جرّبه في ٣٠ ثانية: <https://shenoudaemad.github.io/block-headway/>

## الصور · Screenshots

صور من تشغيل الصفحة نفسها، والرسم البياني محسوب بـ`model.py` من أرقام المشروع.

**١. الصفحة (عربي): الخط الرئيسي ٢٤٫٥ قطار/ساعة عند ١٢٠ كم/س، وزمن الوقوف مع الوقوف ١٤٦٫٨ ثانية.**

![block-headway running, main line, Arabic UI](assets/block-headway-live-ar.png)

**٢. نفس الصفحة لتحت: جدول «إيه اللي يوصّلك للهدف؟» ومنحنى القدرة مع تغيير زمن الوقوف.**

![block-headway results table and dwell curve, Arabic UI](assets/block-headway-results-ar.png)

**٣. الرسم البياني: القدرة مقابل سرعة الخط لثلاث أطوال بلوك.**

![block-headway chart: capacity vs line speed for three block lengths](assets/block-headway-chart.png)

## المشكلة

سرعة أعلى معناها رحلة أسرع، لكن معناها كمان مسافة فرملة أطول، وبلوكات أطول، وزمن أمان أكبر بين كل قطار واللي بعده. يعني في نقطة معينة، كل كيلومتر زيادة في السرعة بيقلل عدد القطارات اللي الخط بيستحملها في الساعة. الأداة دي بتحسب القدرة وزمن الأمان ومسافة الفرملة، وبتوريك النقطة اللي بعدها السرعة بتبقى ضدك.

## جرّبه

في المتصفح: افتح اللينك فوق، أو حمّل الريبو وافتح `index.html`. مفيش مكتبات ولا سيرفر ولا مفتاح.

من الطرفية:

```bash
git clone https://github.com/shenoudaemad/block-headway
cd block-headway
python3 model.py        # القدرة على خط افتراضي
python3 verify.py       # فحوصات ضد المعادلات والنقطة المثلى
```

```bash
python3 model.py --speed 250 --block 4000 --dwell 60 --brake 0.7
```

## الموديل

إشارات بلوك ثابت، بأبسط صورة شائعة:

```
مسافة الفرملة   d_b  = v² / (2b)
زمن الأمان      h_s  = t_r + (d_b + L_train + L_block) / v + margin
زمن الأمان مع وقوف h_st = h_s + dwell
القدرة          C    = 3600 / h_st        (قطار في الساعة، اتجاه واحد)
```

- `v` بالثانية/متر، `b` عجلة الفرملة، `t_r` رد الفعل وبناء الفرملة، `L_train` طول القطار، `L_block` طول البلوك، `margin` هامش أمان.
- أقل طول بلوك مسموح = `d_b + L_train`. لو البلوك أقصر من كده، الصفحة بتحذّر إن القطار مش هيلاقي مساحة يقف فيها جوه بلوك واحد.
- **النقطة المثلى:** زمن الأمان بيقل مع السرعة وبعدين يزيد، وبيوصل لأقل قيمة عند `v* = √(2b(L_train + L_block))`. الحاسبة بتلاقيها عدديًا، و`verify.py` بيتأكد إن الرقم اللي طلع من المسح مطابق للمعادلة دي في حدود نصف كيلومتر/ساعة.

## أرقام محسوبة

| الخط | القدرة | زمن الأمان | مسافة الفرملة | أقل بلوك | أعلى قدرة عند |
|---|---|---|---|---|---|
| رئيسي ١٢٠ كم/س، بلوك ١٥٠٠ م، وقوف ٤٥ ث | ٢٤.٥ قطار/س | ١٤٦.٨ ث | ٩٢٦ م | ١٬١٢٦ م | ١٦٣ كم/س |
| مترو ٨٠ كم/س، بلوك ٦٠٠ م، وقوف ٣٠ ث | ٣٩.٢ قطار/س | ٩١.٧ ث | ٢٧٤ م | ٣٩٤ م | ١٣٠ كم/س |
| سريع ٢٥٠ كم/س، بلوك ٤٠٠٠ م، وقوف ٦٠ ث | ١٧.٨ قطار/س | ٢٠٢ ث | ٣٬٤٤٥ م | ٣٬٨٤٥ م | ٢٠٩ كم/س |
| قديم ٦٠ كم/س، بلوك ١٢٠٠ م، وقوف ٦٠ ث | ١٧.٧ قطار/س | ٢٠٢.٨ ث | ٣٤٧ م | ٥٩٧ م | ١٢٣ كم/س |

الخط السريع بيطلع قدرة أقل من خط ١٢٠، لأن الفرملة من ٢٥٠ محتاجة حوالي ٣.٤ كم وبلوك ٤ كم، وده بياكل زمن الأمان كله.

## الحدود الصادقة

- **موديل مبسّط للبلوك الثابت.** القطار اللي ورا بيسيب مسافة = مسافة الفرملة + طول القطار + بلوك كامل. الإشارات الحقيقية بتحسب عدد البلوكات بين القطراين، والنتيجة بتتغير معاها.
- **فرملة ثابتة.** الواقع بيتغير مع الميل وحالة القضبان والحمل، والقدرة بتتحدد بأضعف قطار مش بأحسن واحد.
- **مفيش قطارات مختلطة.** كل القطرات بنفس السرعة والفرملة، والخلط بين سريع وبطيء بيقلل القدرة بشكل كبير.
- **الوقوف رقم واحد لكل محطة.** إعادة احتلال الرصيف، تعارضات التقاطعات، وإشارات الدخول مش محسوبة.
- **قدرة نظرية على خط مثالي**، مش جدول تشغيل ولا وعد بقدرة حقيقية.
- **مفيش قياسات من خط حقيقي.** كل الأرقام الافتراضية افتراضات معلنة.

## الملفات

| الملف | إيه فيه |
|---|---|
| `index.html` | الواجهة: متغيرات، قدرة، تقسيم زمن الأمان، شارتين، عربي وإنجليزي |
| `model.js` | الموديل، شغال في المتصفح وفي node |
| `model.py` | نفس الموديل بايثون + سطر أوامر |
| `verify.py` | فحوصات ضد المعادلات والنقطة المثلى واتجاه التأثير |

## الرخصة

MIT.

</div>

---

# block-headway (English)

**How many trains an hour can a signalled line carry? Capacity is set by braking distance, block length and station dwell, and it does not keep rising with speed.**

Live: <https://shenoudaemad.github.io/block-headway/>

## The problem

A faster line means shorter journeys, but also longer braking distances, longer blocks and a bigger safety headway between trains. Past a point, every extra km/h costs trains per hour. This computes the capacity, the headway and the braking distance, and shows where the peak is.

## Try it

Open the live link, or clone and open `index.html`. No build, no server, no key.

```bash
git clone https://github.com/shenoudaemad/block-headway
cd block-headway
python3 model.py
python3 verify.py
```

## The model

Simplified fixed-block signalling:

```
braking distance    d_b  = v² / (2b)
signal headway      h_s  = t_r + (d_b + L_train + L_block) / v + margin
headway with dwell  h_st = h_s + dwell
capacity            C    = 3600 / h_st        (trains per hour, one direction)
```

The minimum block length is `d_b + L_train`; the page warns when the block is shorter than that, because then a train cannot stop inside one block. The headway has a minimum at `v* = √(2b(L_train + L_block))`. The page finds that point numerically and `verify.py` checks it against the closed form to within 0.6 km/h.

## Worked numbers

| Line | Capacity | Headway | Braking distance | Min block | Best at |
|---|---|---|---|---|---|
| main line 120 km/h, 1500 m block, 45 s dwell | 24.5 trains/h | 146.8 s | 926 m | 1126 m | 163 km/h |
| metro 80 km/h, 600 m block, 30 s dwell | 39.2 trains/h | 91.7 s | 274 m | 394 m | 130 km/h |
| high speed 250 km/h, 4000 m block, 60 s dwell | 17.8 trains/h | 202 s | 3445 m | 3845 m | 209 km/h |
| old line 60 km/h, 1200 m block, 60 s dwell | 17.7 trains/h | 202.8 s | 347 m | 597 m | 123 km/h |

The 250 km/h line carries fewer trains than the 120 km/h one, because stopping from 250 km/h needs about 3.4 km and a 4 km block, which eats the whole headway.

## Honest limits

- **Simplified fixed-block model.** The following train keeps braking distance + train length + one full block. Real signalling counts blocks between trains and the numbers move with it.
- **Constant braking rate.** Reality varies with gradient, rail condition and load, and capacity is set by the weakest train, not the best one.
- **No mixed traffic.** Every train has the same speed and braking; mixing fast and slow trains cuts capacity a lot.
- **One dwell number per station.** Platform reoccupation, junction conflicts and approach signals are not modelled.
- **A theoretical capacity on an ideal line**, not a timetable and not a promise of real capacity.
- **No measurements from a real line.** Every default is a stated assumption.

## Licence

MIT.
