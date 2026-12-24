#import "refs.typ": REFS
#let meta = json("meta.json")
// a number computed by the programs, and the result it must agree with; a number taken from a source or a rule
#let v(text, path, digits: auto, scale: 1) = text
#let f(text, key) = text
#let c(..keys) = [\[#keys.pos().map(k => {
  let n = REFS.position(r => r.key == k)
  assert(n != none, message: "unknown reference " + k)
  link(label("ref" + str(n + 1)), str(n + 1))
}).join(", ")\]]
#let todo(body) = box(fill: rgb("#ffe1d2"), inset: (x: 3pt, y: 1.5pt), radius: 2pt)[*Waiting for data:* #body]

#set document(title: meta.title, author: meta.author, date: datetime(year: 2026, month: 12, day: 24))   // a fixed date, so that the same text gives the same file
#set page(paper: "a4", margin: (x: 1.9cm, top: 1.6cm, bottom: 1.6cm), numbering: "1", footer: context [
  #set text(8pt, fill: rgb("#666666"))
  Preprint, not peer reviewed #h(1fr) #counter(page).display()
])
#set text(font: "Libertinus Serif", size: 9.9pt, lang: "en")
#set par(justify: true, leading: 0.6em, spacing: 0.9em)
#set heading(numbering: "1.1")
#show heading.where(level: 1): it => block(above: 1.35em, below: 0.7em, text(13pt, weight: "bold", it))
#show heading.where(level: 2): it => block(above: 1.1em, below: 0.55em, text(10.8pt, weight: "bold", it.body))
#show figure.caption: it => block(width: 100%, align(left, text(9pt)[*#it.supplement #context it.counter.display(it.numbering).* #it.body]))
#show link: it => text(fill: rgb("#1b64be"), it)
// a number stays on one line with its unit, a name with its number
#show regex("\d (%|(K|km|µm|sigma|hPa|m/s|h|min|UTC|N|E|kilotons|megatons?)\b)"): it => it.text.replace(" ", sym.space.nobreak)
#show regex("(Nimbus|Vela|Apollo|Opus|Tests?) \d"): it => it.text.replace(" ", sym.space.nobreak)
#set table(stroke: none, inset: (x: 5pt, y: 4pt), align: left)
#set figure(gap: 0.7em, placement: auto)

#align(center)[
  #text(8.5pt, fill: rgb("#666666"))[Preprint, not peer reviewed #sym.dot.c #meta.date]
  #std.v(0.4em)
  #text(17pt, weight: "bold")[#meta.title]
  #std.v(0.3em)
  #text(11pt)[#meta.author]
  #linebreak()
  #text(9pt)[The AI system Claude did the analysis and wrote the text. “We” means the author and Claude (see “How AI was used”).]
  #linebreak()
  #text(9pt)[Code, data and history: #link(meta.repo)]
]
// BODY

#block(inset: (x: 1.2em, y: 0.6em))[
  #set text(9.5pt)
  *Abstract.* At half past noon Beijing time on #f("16", "rules") October 1980 China exploded a nuclear weapon in the air above Lop Nur. NASA's weather satellite Nimbus 7 passed #v("2 h 04 min", "summary/image_after_test") later. Its infrared image shows a cold cloud about #v("150", "summary/cloud_km", digits: -1) km from ground zero, with clear sky around it, #v("73", "observation/patch/depth_k") K, or degrees Celsius, colder than the desert. Is it the cloud of the test? We fixed five tests, with their rules and odds, before we opened the data for them. Another satellite, NOAA-6, passed #v("1 h 33 min", "summary/noaa6_second/before") before the explosion. Its original recording shows the whole area from which the wind could have brought a natural cloud, and that area was clear. But one could still have formed in the #v("3.6", "summary/noaa6_second/hours_before_our_image") hours before our image. The wind could have carried air from ground zero to the cloud, as an earlier look at balloon data had led us to expect. In the weather data the air there is drier than at most natural clouds, but the satellite itself points to somewhat moister air. We imagined #v("1,604", "test3_placebo/primary/trials") tests at other times and places. In #v("16", "test3_placebo/primary/hits") of them, or #v("1.0", "test3_placebo/primary/rate", scale: 100) %, a natural cloud would have fooled us. But two of these clouds stood out from the ground almost as much as ours, so by our rule this test is not passed. One of them, from October 1979, looks much like ours. And on the day before the test a natural cloud that stood out half as much passed nearly the same place. A news report put the main cloud at #v("9", "test5_records/main_layer_km/0") to #v("12", "test5_records/main_layer_km/1") km two days later. Ozone data say nothing. By our rules the probability that this is the cloud of the test is #v("99", "verdict/central", scale: 100) %, or #v("88", "verdict/least", scale: 100) % with the least favourable assumptions. Our verdict is: supported, but not confirmed. The #v("99", "verdict/central", scale: 100) % looks more certain than it is. Nobody has measured the chance that such a cloud can still be seen after two hours. We assume #f("0.3", "rules"). With #f("0.1", "rules") the #v("99", "verdict/central", scale: 100) % becomes #v("97", "verdict/central_if_seen_less", scale: 100) %. Other choices that can be defended, made one at a time, move the #v("99", "verdict/central", scale: 100) % (#v("88", "verdict/least", scale: 100) %) to between #v("96", "verdict/range/central/low", scale: 100) and #v("99.9", "verdict/range/central/high", scale: 100, digits: 1) % (#v("65", "verdict/range/least/low", scale: 100) and #v("92", "verdict/range/least/high", scale: 100) %), and the two worst together to #v("87", "verdict/two_at_once/central/low", scale: 100) % (#v("40", "verdict/two_at_once/least/low", scale: 100) %). The recording of NOAA-6 came last. Until then a faulty rule for a second instrument, which took warm desert for a cold cloud, made one test a fail, the probability by our rules was #v("32", "verdict/before_the_orbit_file/hirs_rule_as_written/central", scale: 100) %, and our verdict was undetermined. We had fixed beforehand that this recording would replace that result, whatever it showed.
]

= What happened that day

At #f("04:30", "upi17") UTC, half past noon in Beijing, China exploded a nuclear weapon in the air over its test site near Lop Nur. The US Energy Department announced it on the same day and put its strength between #f("200", "upi17") kilotons and #f("1", "upi17") megaton #c("upi17", "aecjp"). China confirmed it a day later in one line #c("upi17"). Later sources say #f("0.6", "unscear") #c("unscear") or #f("0.7", "reed") megatons #c("reed", "wright"). A report of #f("2026", "carmichael") from Los Alamos lists #f("0.73", "carmichael") and finds #f("1.15", "carmichael"), with a range from #f("0.58", "carmichael") to #f("2.31", "carmichael"), from the records of one seismic station #c("carmichael"). No country has tested in the atmosphere since #c("reed").

We use the time and place that Gupta computed from seismic waves: #f("04:30:29.67", "gupta") UTC at #f("40.719", "gupta") N, #f("89.651", "gupta") E #c("gupta"). He located this explosion together with others and tied them to one whose place is known from satellite images. A British study without such a fixed point got clearly different places for these tests, as he says himself. The International Seismological Centre lists the same time and place as a reference event #c("isc"). Its own solution, from only #f("7", "isc") readings, lies #v("72", "test5_records/km_from_the_place_used/ISC Bulletin, event 637150") km to the north-east of it, and none of the #v("6", "test5_records/other_air_bursts/count") other air bursts in Gupta's list is closer than #v("56", "test5_records/other_air_bursts/nearest_to_the_isc_place_km") km to that point. The Los Alamos list has a place #v("9", "test5_records/km_from_the_place_used/Carmichael and Williams 2026, Table 1") km from Gupta's.

We found no official or measured height of the burst. Lists say #f("0.8", "carmichael") km #c("carmichael") and #f("8", "lipikhina") km #c("lipikhina"), and a study of debris says low altitude #c("sadasivan"). A soldier who watched from #f("80", "wang") km away wrote in #f("2020", "wang") that the bomb went off about #f("2", "wang") km above the ground. He also wrote that about two hours later, when the cloud had slowly drifted far away, his group was sent to ground zero. His time of the explosion, noon in Beijing, is half an hour too early #c("wang").

We found no published base and top of the cloud either. Two days later the news agency UPI wrote that the main cloud was at #f("30,000", "upi18") to #f("40,000", "upi18") feet, which is #v("9.1", "test5_records/main_layer_km/0") to #v("12.2", "test5_records/main_layer_km/1") km, with other debris lower and slower. The story does not say who had worked this out #c("upi18"). Aircraft collected fresh debris over Poland on the #f("9", "kownacka")th day #c("kownacka"), over Michigan in December at #f("11.3", "roberts") to #f("13.1", "roberts") km #c("roberts"), and over North America in April at up to #f("19.2", "leifer") km #c("leifer"). The flights over America took no samples below #v("11.3", "test5_records/lowest_sampled_km") km, so they say nothing about debris lower down. An average curve for the middle latitudes, drawn from older tests, puts the base and the top of such a cloud near #f("8.5", "telegadas") and #f("15.5", "telegadas") km for #f("0.6", "telegadas") megatons, and near #f("10", "telegadas") and #f("18", "telegadas") km for #f("1.15", "telegadas") megatons #c("telegadas").

Nimbus 7 crossed the region twice around noon. The first pass would have reached it #v("20", "summary/pass_before_minutes_after_test") minutes after the explosion, but the file has a gap from #v("04:08", "summary/gap_start") to #v("04:54", "summary/gap_end") UTC. The second pass came at #f("06:34", "thirdata") UTC. This paper is about its image.

As far as we could find, nobody has reported this cloud before. In about #v("200", "test5_records/searches", digits: -2) searches, most of them in English, we found no satellite picture of this test. The papers that we found about it deal with its fallout #c("sadasivan", "momoshima", "mason"). Whether the American satellite Vela 6911 saw its flash has not been made public #c("wright"). Other tests have been seen from space. Nimbus 4 passed over a test cloud about three hours after the explosion and measured less ozone there, but its authors could not say for certain that nitrogen oxides from the bomb were the cause #c("miller"). Vela 6911 recorded one that must have been the Chinese test of #f("14", "wright") December 1978 #c("wright"). In December 2026 the X user nitarshan, who credits the AI model Claude Opus 5.6 with the find, showed what is very likely the flash of the Chinese test of #f("27", "apollo") December 1968 in photographs by the crew of Apollo 8. Two others checked it, both with the help of AI, and agree. One of them reads a small brown patch in later pictures as the cloud #c("apollo", "panda").

= Data

@tab-data lists what we used. The two Nimbus 7 files of that day are in the repository unchanged, with parts of eight files from other days. For all other data it holds small extracts, checksums and the programs that fetch the originals.

#figure(
  table(columns: (auto, 1fr, auto),
    table.hline(stroke: 0.8pt),
    [*Data*], [*What it is*], [*Used for*],
    table.hline(stroke: 0.4pt),
    [Nimbus 7 THIR #c("thirguide", "thirdata")], [Infrared scans at #f("11.5", "thirguide") and #f("6.7", "thirguide") µm, orbit by orbit], [The cloud, Tests 1 and 3],
    [ERA5 #c("era5", "era5data", "era5ncar")], [Hourly winds, temperature and humidity, rebuilt by a weather model from the observations of the time], [Tests 1 to 4],
    [Weather balloons #c("igra")], [#v("8", "summary/balloon_stations") stations around Lop Nur], [Check of ERA5],
    [NOAA-6 AVHRR, original #c("eumetsat", "eumetsatdata")], [EUMETSAT's record of the pass at #v("02:57", "test2_orbits/passes/1/pass_time") UTC, every sample of its full width at #f("10.8", "rules") µm], [Test 2],
    [NOAA-6 AVHRR, public #c("patmosx", "patmosxdata", "patmosx7")], [The same instrument on a grid of #f("0.1", "patmosxdata") degree, passes joined, versions #f("5.3", "patmosxdata") and #f("7", "patmosx7") of the PATMOS-x record], [Test 2],
    [NOAA-6 HIRS #c("hirsdata")], [Infrared sounder on the same satellite, at #f("11.1", "code") µm, coarser, with the full width of each pass], [Test 2, until the original came],
    [AVHRR, three satellites #c("patmosxdata")], [The same record from TIROS-N for October 1979, NOAA-6 for October 1980 and NOAA-7 for October 1981], [Second estimate for Test 3],
    [Nimbus 7 TOMS #c("tomsdata")], [Daily world maps of ozone], [Test 4],
    [Records of the time], [The sources of the section above], [Test 5],
    [Ground height #c("tiles")], [Elevation on a grid of #f("0.04", "code") degree], [Reading the images],
    table.hline(stroke: 0.8pt),
  ),
  caption: [The data.],
) <tab-data>

= Method

== Reading the image

Nimbus 7 flew about #f("955", "thirguide") km high and crossed the equator northward at local noon #c("thirguide"). Its infrared radiometer, THIR, scanned from side to side. At #f("11.5", "thirguide") µm it measured the temperature of the ground, or of the top of a cloud. Our cloud lies near the edge of the view, #v("70", "observation/corrected/view_zenith") degrees away from the vertical. There, one sample covers about #v("14", "summary/sample_km_along_track") by #v("43", "summary/sample_km_along_scan") km.

We wrote a new decoder from NASA's description of the files. Before the cloud can be put on a map, four things need care.

- Timing. The mirror and the clock that times the samples do not run in step. Each line starts up to #v("1.7", "observation/jitter/largest") samples off, in a pattern that repeats every four lines, and the clock starts again inside each line. Our rule for this can be checked on the edge of the Earth's disc, which was not used to find it. There the scatter falls from #v("0.73", "observation/jitter/edge_scatter_as_stored") to #v("0.05", "observation/jitter/edge_scatter_with_rule") samples.
- Stored positions. The file gives #f("92", "code") positions per line, but only #f("32", "rules") of them were computed. The others lie on straight lines in between, which is wrong by up to a whole sample near the edge of the view. We use the computed ones and place every sample by its own scan angle.
- Pointing. High ground is colder than low ground, so the image can be fitted to a terrain map, along the slanted line of sight and with the warmth of sunlit slopes. With #v("4,301", "observation/registration/samples") clear samples, all corrections together move the middle of the cloud #v("43", "observation/corrected/east_of_file_km") km east and #v("8", "observation/corrected/north_of_file_km") km north of the place in the file. Other choices in the fit move it by up to #v("7", "summary/largest_other_fit_km") km. We take the place to be good to about #f("10", "log") km.
- Slant. Seen from the side, a cloud top appears shifted away from the satellite, here by #v("2.8", "observation/corrected/parallax_km_per_km") km to the east per km of height.

The cloud does not fill the samples, so even the coldest reading, #v("229.5", "observation/as_filed/t_min") K, is warmer than the cloud. The second channel, at #f("6.7", "thirguide") µm, lets us separate cloud from ground, but it sees a wider spot. We measured this spot on other clouds of the same orbit and tried the method on artificial clouds of known temperature. It gives #v("219", "observation/two_channel/kelvin") K for our cloud, with a wide range: #v("204", "observation/two_channel/low") to #v("224", "observation/two_channel/high") K holds two thirds of the cases. At #f("97.5", "code") % confidence the top was no warmer than #v("229", "observation/two_channel/high95") K. At the same confidence the method finds no limit on the cold side. Two errors would make the cloud look too cold: we leave out the water vapour above it, about #f("2", "code") K, and with the spot size of NASA’s guide, which fits the image less well, the method would read #v("8", "summary/spot_of_the_guide_reads_warmer_by_k") K more. In ERA5 the air above that place has #v("219", "observation/two_channel/kelvin") K at #v("10.5", "test1_wind/height_from_temperature/km") km. From there up to about #f("20", "rules") km it stays between #f("219", "rules") and #f("210", "rules") K. So the temperature gives a lowest height for the top, about #v("9", "test1_wind/height_from_temperature/low_km") km, but no highest one. For a top at #v("10.5", "summary/height_km") km the middle of the cloud was at #v("40.22", "summary/cloud_lat") N, #v("91.35", "summary/cloud_lon", digits: 2) E, #v("154", "summary/cloud_km") km east-southeast of ground zero (@fig-map).

#figure(image("../figures/fig1_cloud.png", width: 82%), caption: [The cloud in the Nimbus 7 image of #f("16", "rules") October 1980, #f("06:34", "thirdata") UTC, corrected. Dark is cold. The orange cross is ground zero. In b the orange dot is the true place of the cloud for a top at #v("10.5", "summary/height_km") km. The short line shows the shift by the slanted view.]) <fig-map>

@fig-days shows the same place on the days before and after. On the #f("14", "rules")th and the #f("17", "rules")th it was clear. On the #f("15", "rules")th natural clouds crossed it. At #v("04:32", "other_days/day_before/clock/0") UTC one lay #v("56", "other_days/day_before/first/true_km") km from ground zero. At #v("06:15", "other_days/day_before/clock/1") one lay #v("185", "other_days/day_before/second/true_km") km from it, only #v("29", "other_days/day_before/second/km_from_the_place_of_the_cloud") km from where our cloud was a day later. It was #v("35", "other_days/day_before/second/depth_k") K colder than its surroundings, half as much as ours, it covered #v("5,000", "other_days/day_before/second/area_km2") km², and #v("90", "other_days/day_before/second/ring_clear", scale: 100) % of the ring around it was clear. A third one in the same image was strictly isolated like ours, #v("44", "other_days/day_before/most_isolated/depth_k") K colder than its surroundings and #v("7,700", "other_days/day_before/most_isolated/area_km2") km² large, but it lay #v("200", "other_days/day_before/most_isolated/true_km") km north-north-east of ground zero, where no debris would have gone.

#figure(image("../figures/fig2_days.png", width: 75%), caption: [The same place in all passes from #f("14", "rules") to #f("17", "rules") October 1980 that we hold and that show it. Times are UTC, dark is cold. The orange cross is ground zero, and the ellipse marks where our cloud appeared on the #f("16", "rules")th.]) <fig-days>

== What other sessions found

A separate session, that is another run of the same AI model without our numbers, code or pictures, decoded the raw file once more with its own programs. It confirms the time and the coldest reading, and the comparison showed that our first position was wrong. Later a reviewer, also a separate session, showed that our second position was still wrong, and that our first cloud temperature, #f("225", "log") K, came from a faulty method. Our three positions differ by up to #v("34", "summary/first_version_off_km") km. Each time we ran the tests that depend on it again, Tests 1, 2 and 4. The results of all three versions are in the repository.

The first session's place for the cloud now lies #v("6", "summary/blind_centre_off_km") km from ours. Its cloud temperature, #v("226", "blind_reanalysis/top_temperature_k") K, is within our wide range and means a height of #v("9.4", "summary/blind_top_in_air_of_the_day_km") km in the air of that day. Among #v("12", "blind_reanalysis/patches_found") isolated cold patches over clear land in the whole orbit it ranks this cloud first. Two longer cloud groups with a little more contrast just missed its size limit. It was not fully blind: the prompt that started it named the question. And its first search rule missed the cloud, which lies near the edge of the view. It wrote the second rule after it had recognised the region.

== Rules first, data second

For every test we wrote down what we expected if the cloud came from the test, what we expected if it was natural, the exact rules, and the odds that each result carries. This file, PREDICTIONS.md, was committed and sent to GitHub before the data were opened. Its later additions carry the date and say what was known. @tab-order shows the order.

#figure(
  table(columns: (1fr, auto, auto, auto),
    table.hline(stroke: 0.8pt),
    [*Test*], [*Rules on GitHub*], [*Data opened*], [*Result committed*],
    table.hline(stroke: 0.4pt),
    ..json("../results/timeline.json").rows.map(r => (r.name, r.on_github, r.opened, r.result)).flatten(),
    table.hline(stroke: 0.8pt),
  ),
  caption: [Order of events, in UTC on #f("24", "rules") December 2026. Only the times of the rules come from outside, from the clock of GitHub. Those of the data are our own record, and those of the results are from the Git history. The limit between moist and dry air follows from the images of Test 3. It was sent to GitHub before we opened the moisture at the cloud.],
) <tab-order>

Some answers were half known when we wrote the rules, and PREDICTIONS.md says so. Balloon winds had already carried air from #f("9.3", "rules") km to a place near the cloud, so a good fit in Test 1 earns nothing. We had counted natural patches in the seven passes at hand, #f("12", "rules") with our strict definition of isolation and #f("79", "rules") with the loose one, before we made the strict one the main rule. Our cloud is strictly isolated. The heights in the UPI story had been reported to us when we set the window for Test 5. And in Test 2 the rules for HIRS, for version #f("7", "rules") of the public record and for the original recording were written after about half of the search area had been seen clear, and the way to read the original after about three quarters. What each answer of the original would mean for the odds stood in the README on GitHub before we opened it.

== Finding cold patches

One program looks for cold patches in every image, with the same settings for this cloud and for all others. It puts the image on a #f("10", "rules") km grid, corrects for the height of the ground and compares every cell with the clear surroundings within #f("150", "rules") km. A patch is a connected group of cells at least #f("15", "rules") K colder than that, with a core at least #f("30", "rules") K colder and an area of #f("500", "rules") to #f("30,000", "rules") km². It is strictly isolated if at least #f("95", "rules") % of a ring #f("20", "rules") to #f("60", "rules") km around it is clear, and loosely isolated from #f("80", "rules") % on. By this measure our cloud covers #v("6,500", "observation/patch/area_km2") km², its core is #v("73", "observation/patch/depth_k") K colder than its surroundings, and #v("100", "observation/patch/ring_clear", scale: 100) % of the ring is clear.

== From tests to a probability

The odds start from one question: how much more likely is such a patch, in such a place, if it came from the test than if it did not?

- If it came from the test, the cloud must still be visible after two hours. We assume a chance of #f("0.3", "rules"), and #f("0.1", "rules") in the least favourable case. It must also lie in the area where the wind takes it, which holds #f("90", "rules") % of the predictions. Our cloud does, and it even lies in the smallest area that holds #v("50", "real_case/smallest_share_that_holds_it", scale: 100) % of them.
- If it did not, nature must have put an isolated cold patch into the same area by chance. Test 3 measures how often that happens.

The odds are then multiplied by a ratio for the moisture of the air (Test 1), for a faint cool strip in the image (Test 1), for the image before the test (Test 2) and for ozone (Test 4), if it says anything. In the least favourable case every ratio that helps the claim is replaced by its square root, every ratio that hurts it stays, and the hit rate of Test 3 is replaced by its upper limit. All ratios, or for the moisture the way to measure it, were fixed beforehand and are listed in PREDICTIONS.md.

The verdict follows from a scale. Confirmed needs #f("99", "rules") % with the central values, #f("90", "rules") % with the least favourable ones, and Tests 1, 2 and 3 passed. Supported needs #f("90", "rules") % with the central values and no failed test. Refuted means #f("10", "rules") % or less. Everything else is undetermined.

= Results, test by test

@tab-score gives the result of each test and the number that decided it.

#figure(
  table(columns: (auto, auto, 1fr),
    table.hline(stroke: 0.8pt),
    [*Test*], [*Result*], [*Key number*],
    table.hline(stroke: 0.4pt),
    ..csv("../results/scorecard.csv").slice(1).map(r => ([#r.at(0). #r.at(1)], [*#r.at(2)*#if r.at(3) != "" [\ #text(8.5pt)[(#r.at(3) by the rule for HIRS\ exactly as first written)]]], r.at(4))).flatten(),
    table.hline(stroke: 0.8pt),
  ),
  caption: [Scorecard, filled in from the results files. DU means Dobson units.],
) <tab-score>

== Test 1: the air

We released air above ground zero at every half kilometre from #f("3", "rules") to #f("18", "rules") km and followed it in the ERA5 winds until the image was taken (@fig-wind). Our rule looks at the heights from #f("8", "rules") to #f("11", "rules") km. One of them must end within #f("2", "rules") sigma of the cloud, where one sigma is our estimate of the combined error of winds, start and image: #f("22.6", "rules") km east to west and #f("21.7", "rules") km north to south. The highest, #v("11", "test1_wind/best/release_km") km, fits best. It ends #v("34", "test1_wind/best/miss_km") km from the cloud, or #v("1.5", "test1_wind/best/sigma") sigma. So by our rule the wind fits.

This is the edge of the window, not the best fit of all. Air from #v("11", "summary/heights_within_2_sigma/0/0") to #v("12.5", "summary/heights_within_2_sigma/0/1") km and from #v("14.5", "summary/heights_within_2_sigma/1/0") to #v("18", "summary/heights_within_2_sigma/1/1") km fits, and #v("17.5", "summary/wind_best_of_all/release_km") km fits best, with #v("0.3", "summary/wind_best_of_all/sigma") sigma. Air from #v("10.5", "summary/wind_height_from_temperature/release_km") km, the height that goes best with the temperature of the cloud, just misses, by #v("2.1", "summary/wind_height_from_temperature/sigma") sigma, and air from #v("9.5", "summary/wind_9.5/release_km") km by #v("3.1", "summary/wind_9.5/sigma") sigma. If this is the cloud of the test, we see debris from about #v("11", "summary/heights_within_2_sigma/0/0") km and above. The temperature allows that. If debris filled the whole height of an average cloud of #f("0.6", "telegadas") megatons, #v("8.5", "summary/average_cloud/0.6_mt/from_km") to #v("15.5", "summary/average_cloud/0.6_mt/to_km") km, its middle would lie #v("20", "summary/average_cloud/0.6_mt/miss_km") km from our cloud, in air of #v("218", "summary/average_cloud/0.6_mt/air_k") K on average. We worked this out after the tests and do not count it.

A fit with the wind is weaker evidence than it looks. Winds blow in some direction every day, and a natural cloud drifts with them as well. Test 3 measures how often a natural cloud would fit equally well, so the wind does not count a second time. The same holds for the shape. The other session finds a streak drawn out toward #v("103", "blind_reanalysis/bearing_deg") degrees, or east-southeast, and debris from #f("8", "log") to #f("12", "log") km would point toward #v("100", "summary/debris_line_8_to_12_km/bearing") degrees. But the same winds draw out cirrus.

ERA5 already contains the balloon data of that day. Its winds differ from #v("93", "check_balloons/layer_200_400/winds") balloon winds at these heights (#f("200", "log") to #f("400", "log") hPa) by #v("2.1", "check_balloons/layer_200_400/rms_u") m/s per component. We had assumed #f("2.5", "rules") m/s.

#figure(image("../figures/fig3_wind.png", width: 80%), caption: [Predicted against observed position. a: where ERA5 carries air that starts above ground zero at the heights given in km. The orange dot is the cloud for a top at #v("10.5", "summary/height_km") km. For a higher top it lies #v("2.8", "observation/corrected/parallax_km_per_km") km farther west per km. b: distance between prediction and cloud for each height, with the place of the cloud worked out for that height, in units of the expected error.]) <fig-wind>

The moisture of the air is the more important half of this test, because natural ice cloud needs moist air. For #v("484", "test1_moisture_rule/natural_patches") natural clouds in the images of Test 3 we took the highest humidity over ice that ERA5 has within #f("75", "rules") km of them and between #f("8", "rules") and #f("11", "rules") km, computed after Murphy and Koop #c("murphy"). One in five has less than #v("74", "test1_moisture_rule/threshold_rh_percent") %. This became the limit, on GitHub before we opened the humidity of #f("16", "rules") October 1980. At our cloud ERA5 has #v("60", "test1_moisture/rh_max_at_cloud") %, and in the two and a half hours before the image never more than #v("68", "summary/moisture/highest_of_all") % along its path. So by our rule the air was too dry for cirrus, and Test 1 is passed. Air below the limit is #v("2.5", "test1_moisture/ratio") times as common on clear days as at natural clouds, and the odds are multiplied by this.

This is a hint and not a proof. #v("14", "test1_moisture/share_of_natural_patches_drier", scale: 100) % of the natural clouds stood in air that was drier still, among them #v("10", "summary/moisture/natural_50k_deep_and_drier") of the #v("81", "summary/moisture/natural_50k_deep") that were at least #f("50", "code") K colder than their surroundings. ERA5 has almost no cloud of its own at our cloud, but the same is true for #v("23", "summary/moisture/natural_with_no_more_era5_cloud", scale: 100) % of the natural ones. A separate session of Claude got the same numbers, but it showed how fragile the word dry is. #v("5", "humidity_check/other_ways_that_call_the_air_moist") of #v("15", "humidity_check/other_ways") other ways to set the rule would have called this air moist. And the water vapour that Nimbus 7 measured around our cloud, at #f("6.7", "thirguide") µm, points to air #v("1.2", "humidity_check/satellite/times_as_moist") times as moist as in ERA5 (#v("0.9", "humidity_check/satellite/times_as_moist_low") to #v("1.5", "humidity_check/satellite/times_as_moist_high"), or #v("1.3", "humidity_check/satellite/times_as_moist_by_its_first_version") by the first version of its method). If ERA5 is corrected by this everywhere, our air counts more likely as moist than as dry, with a chance of #v("58", "humidity_check/satellite/chance_moist_whole_column", scale: 100) to #v("71", "humidity_check/satellite/chance_moist", scale: 100) %. With only the natural clouds that are surely high it is #v("18", "humidity_check/clouds_that_are_surely_high/chance_moist_whole_column", scale: 100) to #v("46", "humidity_check/clouds_that_are_surely_high/chance_moist", scale: 100) %. So the satellite cannot decide it, and we do not know how good ERA5 is at these heights for that time. If the air counts as moist, the probability is #v("96", "verdict/reported_only/air_moist_after_all/central", scale: 100) % (#v("74", "verdict/reported_only/air_moist_after_all/least", scale: 100) %).

One detail of the image speaks against the claim, and we made a rule for it in advance. A faint strip runs from the cloud over ground zero and #f("20", "rules") to #f("40", "rules") km beyond it, against the wind at the height of the cloud. It is #v("1.6", "summary/strip_kelvin") K cooler than its sides (#f("4", "rules") K with our first position). Low dust could do this only if the wind near the ground blew the other way. In ERA5 the lowest air does move #v("30", "summary/lowest_air_km") km toward the west-northwest, where the strip is. But in our calculation only #v("9.3", "test1_wind/strip/share_upwind", scale: 100) % of the low debris would appear there, just short of the #f("10", "rules") % that the rule asks for. The odds are therefore multiplied by #v("0.6", "test1_wind/strip/ratio").

== Test 2: before the test

A natural cloud could have been there before the explosion, farther upwind. Our rule puts the chance of that at one half. The cloud of the test could not.

NOAA-6 passed at #v("01:17", "test2_version7/passes/0/pass_time") and #v("02:57", "test2_version7/passes/1/pass_time") UTC. We followed the cloud backward with the ERA5 winds to find where it would have been if it was natural. The first version of these areas was committed before we opened any NOAA-6 image. After each correction of the position they were computed again by the same rule. For the second pass the area covers #v("57,500", "test2_version7/passes/1/areas/corrected/area_km2", digits: -2) km².

#figure(image("../figures/fig4_before.png", width: 76%), caption: [NOAA-6 on the morning of the test. The orange line encloses the area where the cloud would have been, had it been natural. a is from the public record, which joins the passes, so it shows only a part of its area. b is the original recording. The black ring marks where the cloud appeared later, and the orange cross is ground zero.]) <fig-before>

The original recording of the second pass shows the whole area, and it was clear (@fig-before). The coldest of the #v("1,628", "orbit_details/0257/in_the_area/samples") samples in it reads #v("277", "orbit_details/0257/in_the_area/coldest_k") K. The greatest contrast on our grid is #v("9", "test2_orbits/passes/1/greatest_contrast") K, against #v("73", "observation/patch/depth_k") K for our cloud. Our rule asks for at least #f("80", "rules") % of the area and for no patch #f("30", "rules") K or more colder than its surroundings. So Test 2 is passed.

We looked for weak points afterward. All the paths along which our calculation lets a natural cloud arrive were clear, also with heights from #f("5", "code") to #f("18", "code") km instead of #f("7", "rules") to #f("12", "rules"). The place where the cloud stood later was clear too, at #v("284", "orbit_details/0257/place_of_the_cloud/coldest_k") K or more. The nearest cold cloud lay #v("108", "orbit_details/0257/cold_clouds_outside/0/km_from_the_area") km outside the area, to the north-north-east, and the wind would have brought it no closer than #v("284", "orbit_details/0257/cold_clouds_outside/0/closest_to_our_cloud_later_km") km to ours. So if our cloud was natural, it formed, or grew out of something too faint to see, in the #v("3.6", "summary/noaa6_second/hours_before_our_image") hours between the two images. We have no image from these hours.

This recording came last, and it changed the result. EUMETSAT gives it to registered users #c("eumetsatdata"). Until then we had the public record, which joins neighbouring passes. It shows #v("24", "test2_version7/passes/0/areas/corrected/visible", scale: 100) % of the area of the first pass and #v("74", "test2_version7/passes/1/areas/corrected/visible", scale: 100) % of the second, all clear. By our rule that was unclear. A second instrument on the same satellite, the sounder HIRS, records the full width of each pass, but by bad luck it was calibrating itself just as it crossed the middle of the area. Our rule for HIRS did not foresee such a gap. Its limit for a cold patch shrank to #v("0.5", "test2_hirs/passes/1/rules/as_written/patch_from_k") K, and warm desert, at #v("284", "test2_hirs/passes/1/coldest_k") to #v("287", "test2_hirs/passes/1/warmest_k") K, counted as cloud. So the rule as written gave a fail. With the limit that follows from the number we had written down beforehand, #v("11", "test2_hirs/passes/1/rules/corrected/patch_from_k") K, it gave unclear. That the original recording would replace all this was on GitHub before we opened the HIRS data, and the program that judged the recording had been there for six hours when we opened it. Where the recording and the public record show the same pass, they agree, with a correlation of #v("0.98", "test2_orbits/passes/1/against_patmosx/correlation") and a median difference of #v("0.0", "test2_orbits/passes/1/against_patmosx/median_difference_k") K.

Of the first pass we have only the public record. In the evening, at #v("12:37", "summary/evening/time") UTC, NOAA-6 had a clear view of the place where the wind would have carried the cloud, about #v("520", "summary/evening/km_from_ground_zero", digits: -1) km from ground zero. No separate cold patch was left there, only the edge of a larger cloud field.

== Test 3: how often nature fools us

For every pass over the region in October 1979, October 1980 and October 1981 we imagine a test, at ground zero and at #f("20", "rules") other places in the deserts of the region, fired as long before the image as the real one. The same program then predicts where the cloud should be and looks for an isolated cold patch there. Every hit is a natural cloud that would have fooled us. Only clear scenes count, where at least #f("80", "rules") % of the area outside cold patches is less than #f("12", "log") K colder than clear ground usually is there in that month. The rule in words did not say what clear means, but the program did from the start. China fired nothing into the air in October 1979 or October 1981.

The test uses #v("155", "summary/thir_files/wanted") Nimbus 7 files, which are free but need a personal login at NASA. Before we wrote the rules we knew #v("2", "summary/thir_files/whole") of them as a whole and #v("6", "summary/thir_files/part") in part. The other #v("147", "summary/thir_files/never_opened") had never been opened.

In #v("1,604", "test3_placebo/primary/trials") imagined tests with a clear scene, a natural cloud lay in the predicted area #v("16", "test3_placebo/primary/hits") times (@fig-placebo). That is #v("1.0", "test3_placebo/primary/rate", scale: 100) %, with an upper limit of #v("1.8", "test3_placebo/primary/upper95", scale: 100) % at #f("95", "rules") % confidence. The rate alone would pass, because the rule allows #f("3", "rules") %. But the rule also allows no hit that is #f("60", "rules") K or more colder than its surroundings, and two are, by #v("70", "lookalikes/deep_hits/0/depth_k") and #v("67", "lookalikes/deep_hits/1/depth_k") K. So the result is unclear.

A separate session of Claude counted again from the raw files, without our programs and numbers. It finds #v("13", "recount/primary/hits") hits in #v("1,549", "recount/primary/trials") imagined tests, or #v("0.8", "recount/primary/rate", scale: 100) %, with a limit of #v("1.6", "recount/primary/upper95", scale: 100) %. With #v("3", "recount/primary/hits_60K") hits from #f("60", "rules") K on, its result is unclear too. #v("9", "summary/recount/found_and_counted_there") of our #v("16", "test3_placebo/primary/hits") hits are among its #v("13", "recount/primary/hits"), but only #v("1", "summary/recount/deep_in_both") deep one is in both counts. In #v("12", "recount/other_ways") other ways to count, the rate lay between #v("0.6", "recount/other_ways_lowest_rate", scale: 100) and #v("1.0", "recount/other_ways_highest_rate", scale: 100) %, and in #v("2", "recount/other_ways_without_a_deep_hit") of them no hit reached #f("60", "rules") K, a pass by our rule. The low rate is solid, but the result depends on a few deep clouds.

The checks also showed three things that we had overlooked. One image file, orbit #v("9923", "file_check/damaged/0/orbit"), is damaged and reads #v("20", "file_check/damaged/0/too_cold_by_k") K too cold. Our program smooths the predicted areas by one grid cell, which makes them about #v("10", "plain_areas/test3/smaller_by", scale: 100) % larger. And when it asks how clear a scene was, it leaves out the whole of a cold patch, also the part outside the area. Our rule says neither. Counted word by word there are #v("14", "plain_areas/test3_word_by_word/primary/hits") hits in #v("1,609", "plain_areas/test3_word_by_word/primary/trials") imagined tests, or #v("0.9", "plain_areas/test3_word_by_word/primary/rate", scale: 100) %, among them the same two deep ones, and without the damaged file #v("16", "file_check/whole_test_again_without_it/primary/hits") in #v("1,602", "file_check/whole_test_again_without_it/primary/trials"). No result changes, neither here nor in Test 2.

We looked at all #v("16", "test3_placebo/primary/hits") hits. Two of them are the same cloud. Most are small or faint: #v("11", "lookalikes/hits_below_50k") of them are less than #f("50", "code") K colder than their surroundings. One of the two deep ones covers only #v("1,000", "lookalikes/deep_hits/1/area_km2") km². But the other is the best look-alike that we found. On #f("28", "code") October 1979 a natural cloud stood over the western Taklamakan, #v("890", "lookalikes/twin_km_from_ground_zero", digits: -1) km west of ground zero and apart from the large cloud fields. Nimbus 7 saw it twice. At #v("04:41", "lookalikes/twin/0/clock") UTC, under almost the same slanted view as our cloud, it was #v("52", "lookalikes/twin/0/depth_k") K colder than the desert and covered #v("13,700", "lookalikes/twin/0/area_km2") km². At #v("06:24", "lookalikes/twin/1/clock"), seen more from above, it was #v("70", "lookalikes/twin/1/depth_k") K colder and covered #v("10,200", "lookalikes/twin/1/area_km2") km². The ERA5 wind links the two places to within #v("21", "lookalikes/twin_carried_by_the_wind/miss_km") km. So nobody can tell from its look alone what our cloud is. What speaks for the test is the place, the hour and, by ERA5, the dry air. At the look-alike ERA5 has up to #v("104", "lookalikes/twin/1/era5_humidity") % humidity over ice and up to #v("86", "lookalikes/twin/1/era5_cloud_cover", scale: 100) % cloud cover in the same layer, at our cloud #v("60", "test1_moisture/rh_max_at_cloud") % and #v("1", "test1_moisture/era5_cloud_fraction", scale: 100) %. The look-alike also had #v("10", "lookalikes/twin/1/other_cold_groups_within_150_km") smaller cold patches within #f("150", "code") km, and ours had none. We saw this only afterward and do not count it.

Some more points:

- Depth. Our cloud stands out from its surroundings more than all #v("109", "lookalikes/strict_natural_patches") strictly isolated natural patches of the three Octobers, but not by much. The deepest of them reaches #v("70", "lookalikes/deepest_natural_k") K. The separate count has #v("118", "recount/natural_patches") such patches and finds the same. The odds do not use this. Of the loosely isolated patches three stand out more than ours, by #v("75", "lookalikes/deeper_with_loose_isolation/2"), #v("76", "lookalikes/deeper_with_loose_isolation/1") and #v("96", "lookalikes/deeper_with_loose_isolation/0") K. With loose isolation the hit rate is #v("3.7", "test3_placebo/loose/rate", scale: 100) %, with a limit of #v("5.0", "test3_placebo/loose/upper95", scale: 100) %.
- The view. We see our cloud #v("70", "observation/corrected/view_zenith") degrees away from the vertical. Of the imagined tests, #v("398", "lookalikes/slanted_views/trials") put their cloud beyond #f("60", "code") degrees. With #v("5", "lookalikes/slanted_views/hits") hits, or #v("1.3", "lookalikes/slanted_views/rate", scale: 100) %, their rate is about the same.
- The place. Of the #v("103", "lookalikes/ground_zero_itself/trials") imagined tests at ground zero itself none was hit, and #v("4", "lookalikes/ground_zero_itself/loose_hits") with loose isolation. That is about what the other places give, and too few to say more. Both deep hits came at one place in the western Taklamakan, #v("22", "lookalikes/deep_hits_apart_km") km apart and in different years, so the mountains there may favour such clouds.
- The real scene only just counts as clear: #v("80.1", "lookalikes/real_scene/clear", scale: 100) %, where #f("80", "rules") % are needed (#v("81", "plain_areas/test3_word_by_word/real_scene/clear", scale: 100) % word by word). Almost all of the rest is the blurred edge of the cloud itself.
- The day before. Had there been a test two hours before the image of #v("06:15", "other_days/day_before/clock/1") UTC on the #f("15", "rules")th, its natural cloud would have lain in the predicted area. It is no hit by our rule: it is only loosely isolated, and only #v("37", "lookalikes/day_before/clear", scale: 100) % of the area was clear.
- Other satellites. Before the NASA files arrived we ran the same program on images of TIROS-N from October 1979 and NOAA-7 from October 1981, also with rules fixed beforehand. The result is much the same: #v("8", "extra_avhrr/sharp/afternoon/hits") hits in #v("678", "extra_avhrr/sharp/afternoon/trials") imagined tests, or #v("1.2", "extra_avhrr/sharp/afternoon/rate", scale: 100) %, with a limit of #v("2.7", "extra_avhrr/sharp/afternoon/upper95", scale: 100) %, the deepest with #v("64", "extra_avhrr/sharp/afternoon/deepest") K. NOAA-6, over cooler ground in the morning and evening of October 1980, has #v("2", "summary/noaa6_by_itself/hits") hits in #v("722", "summary/noaa6_by_itself/trials").

#figure(image("../figures/fig5_placebo.png", width: 82%), caption: [How often nature fools us. a: share of imagined tests with a natural cloud in the predicted area. The dot is the measured rate, the bar reaches to the upper limit. A pass needs at most #f("3", "rules") % and no hit from #f("60", "rules") K on, and #f("10", "rules") % is a fail. b: all isolated natural patches in the Nimbus 7 images of October 1979, October 1980 and October 1981, against the cloud of #f("16", "rules") October 1980. c: our cloud. d and e: the natural cloud that looks most like it, in two passes. All three pictures have the same scale.]) <fig-placebo>

== Test 4: ozone on the next day

The heat of a nuclear fireball turns air into nitrogen oxides, about #f("0.8", "gilmore") times #f("10", "gilmore")#super[#f("32", "gilmore")] molecules per megaton #c("gilmore"), and its radiation makes ozone #c("johnston"). An ice cloud does neither. Studies with Nimbus 4 do not agree on whether this shows above a cloud #c("miller", "christie"), and a review found no statistically significant proof of a loss #c("bauer"). Nimbus 7 also carried TOMS, which mapped ozone every day. It did not see our cloud on the #f("16", "rules")th, because it scanned only to #f("51", "tomsguide") degrees #c("tomsguide"), but it passed over the region downwind on the #f("17", "rules")th.

Before opening any ozone map we computed where the debris would be by then, an area of #v("638,000", "test4_prediction/cloud_8_12_km/area_km2", digits: -3) km² around #v("37.6", "test4_prediction/cloud_8_12_km/centre_lat") N, #v("109.8", "test4_prediction/cloud_8_12_km/centre_lon") E, and how strong the signal should be, using measured absorption of both gases #c("atlas"). For a strength of up to #f("1", "rules") megaton it is at most #v("0.9", "test4_ozone/cloud_8_12_km/largest_expected") Dobson units averaged over the area, or #v("1.1", "test4_ozone/higher_12_18_km/largest_expected") if the debris is higher up, against a natural noise of #v("6.5", "test4_ozone/cloud_8_12_km/noise") units. So this test could hardly find anything, and it did not. The measured difference is #v("9.7", "test4_ozone/cloud_8_12_km/difference_17") units. The other days of the month have #v("0.7", "test4_ozone/cloud_8_12_km/usual_difference") on average, so it stands out by #v("1.4", "test4_ozone/cloud_8_12_km/sigma_17") times the noise.

== Test 5: the records of the time

By our rule this test is passed. A story printed two days later puts the main cloud at #v("9.1", "test5_records/main_layer_km/0") to #v("12.2", "test5_records/main_layer_km/1") km, the records agree on the moment within a minute, one other published place is close to ours, and no record puts all debris above our cloud.

It is a soft pass. The heights rest on one story that does not name its source. With the place of the International Seismological Centre alone the result would be unclear. If the soldier's memory, half an hour off, counted as a record of the time, the test would fail. UNSCEAR puts #f("0.39", "unscear") of the #f("0.5", "unscear") megatons of fission into the stratosphere, by calculation #c("unscear"), and a report from Livermore says only that the debris entered the upper troposphere and lower stratosphere #c("dickerson"). So the records allow our cloud to be a part of the real one, and they do not show it. Test 5 does not enter the odds.

== The verdict

@tab-odds shows the odds. By our rules the probability that the cloud is from the test is #v("99", "verdict/central", scale: 100) % with the central values and #v("88", "verdict/least", scale: 100) % with the least favourable ones, and no test failed. So our verdict is: supported. It is not confirmed. For that, Test 3 would have to be passed, and the least favourable value would have to reach #f("90", "rules") %.

Before the original recording of NOAA-6 came, the verdict was undetermined. By our rules as they then stood, Test 2 was a fail, and the probability was #v("32", "verdict/before_the_orbit_file/hirs_rule_as_written/central", scale: 100) % (#v("6", "verdict/before_the_orbit_file/hirs_rule_as_written/least", scale: 100) %). With the limit for HIRS corrected, which we did only after we had seen its data, it was #v("98", "verdict/before_the_orbit_file/central", scale: 100) % (#v("84", "verdict/before_the_orbit_file/least", scale: 100) %). We had promised to call the claim supported only if it holds under both readings, or if an image like this one shows enough of the area, because HIRS then has no say. The recording could have gone the other way. With a cloud like ours in the area the probability would now be #v("32", "verdict/before_the_orbit_file/if_the_noaa6_file_shows/a_similar_cloud/central", scale: 100) % (#v("6", "verdict/before_the_orbit_file/if_the_noaa6_file_shows/a_similar_cloud/least", scale: 100) %), and with one that closely matches ours #v("12", "verdict/before_the_orbit_file/if_the_noaa6_file_shows/a_cloud_that_closely_matches/central", scale: 100) % (#v("2", "verdict/before_the_orbit_file/if_the_noaa6_file_shows/a_cloud_that_closely_matches/least", scale: 100) %).

The #v("99", "verdict/central", scale: 100) % looks more certain than it is. It says how the odds come out under our own assumptions, and it is no measurement. Of the numbers that enter the odds, the one that matters most is the chance that such a cloud can still be seen after two hours. If it is #f("0.1", "rules") instead of #f("0.3", "rules"), the #v("99", "verdict/central", scale: 100) % becomes #v("97", "verdict/central_if_seen_less", scale: 100) %. The table gives other choices that a careful reader could defend. Made one at a time, they move the #v("99", "verdict/central", scale: 100) % to between #v("96", "verdict/range/central/low", scale: 100) and #v("99.9", "verdict/range/central/high", scale: 100, digits: 1) %, and the #v("88", "verdict/least", scale: 100) % to between #v("65", "verdict/range/least/low", scale: 100) and #v("92", "verdict/range/least/high", scale: 100) %. The two worst together give #v("87", "verdict/two_at_once/central/low", scale: 100) and #v("40", "verdict/two_at_once/least/low", scale: 100) %.

#figure(
  table(columns: (1fr, auto, auto),
    table.hline(stroke: 0.8pt),
    [*Probability that the cloud is from the test*], [*Central*], [*Least favourable*],
    table.hline(stroke: 0.4pt),
    [Our rules as fixed], [#v("99", "verdict/central", scale: 100) %], [#v("88", "verdict/least", scale: 100) %],
    table.hline(stroke: 0.4pt),
    [Chance to be seen after two hours #f("0.1", "rules") instead of #f("0.3", "rules"), nothing else changed], [#v("97", "verdict/central_if_seen_less", scale: 100) %], [],
    [Image before the test left out], [#v("98", "verdict/reported_only/image_before_left_out/central", scale: 100) %], [#v("84", "verdict/reported_only/image_before_left_out/least", scale: 100) %],
    [Moisture of the air left out], [#v("98", "verdict/reported_only/moisture_left_out/central", scale: 100) %], [#v("82", "verdict/reported_only/moisture_left_out/least", scale: 100) %],
    [Air moist enough for cirrus after all, against ERA5], [#v("96", "verdict/reported_only/air_moist_after_all/central", scale: 100) %], [#v("74", "verdict/reported_only/air_moist_after_all/least", scale: 100) %],
    [Loose isolation instead of strict], [#v("97", "verdict/reported_only/loose_isolation/central", scale: 100) %], [#v("72", "verdict/reported_only/loose_isolation/least", scale: 100) %],
    [Odds divided by four, for the four Chinese tests that we looked at], [#v("96", "verdict/reported_only/four_tests_looked_at/central", scale: 100) %], [#v("65", "verdict/reported_only/four_tests_looked_at/least", scale: 100) %],
    [Place of the cloud weighed by the heights that its temperature allows], [#v("99.6", "verdict/reported_only/place_at_the_height_of_its_temperature/central", scale: 100, digits: 1) %], [#v("92", "verdict/reported_only/place_at_the_height_of_its_temperature/least", scale: 100) %],
    [Depth of the cloud counted], [#v("99.9", "verdict/reported_only/depth_counted/central", scale: 100, digits: 1) %], [],
    table.hline(stroke: 0.4pt),
    [Before the original recording of NOAA-6 came, by the rule for HIRS as written], [#v("32", "verdict/before_the_orbit_file/hirs_rule_as_written/central", scale: 100) %], [#v("6", "verdict/before_the_orbit_file/hirs_rule_as_written/least", scale: 100) %],
    [The same, with the limit for HIRS corrected after we had seen its data], [#v("98", "verdict/before_the_orbit_file/central", scale: 100) %], [#v("84", "verdict/before_the_orbit_file/least", scale: 100) %],
    table.hline(stroke: 0.8pt),
  ),
  caption: [The odds. The first row gives the verdict. Each row of the middle part changes one thing in it. The last two rows show what we had before the last file came.],
) <tab-odds>

The last two rows of the middle part would help the claim, but they do not count. The one on the depth rests on this: only #v("6", "verdict/reported_only/depth_counted/as_deep_as_60K") of the #v("109", "verdict/reported_only/depth_counted/natural_patches") strictly isolated natural patches are #f("60", "rules") K or more colder than their surroundings. But nobody knows how cold a test cloud is by then.

= Other explanations

Natural cirrus is the main rival. After the image of NOAA-6 it would have to have formed within #v("3.6", "summary/noaa6_second/hours_before_our_image") hours, in air that ERA5 calls dry. Two clouds are the best arguments that this can happen. The one of October 1979 looks much like ours, though it stood far away, in moist air. The one of the day before passed nearly the same place at nearly the same hour. It stood out half as much and was less isolated, but it was there. In the image of the #f("16", "rules")th itself the sky was clear only around our cloud. The next colder spots lie #v("150", "other_days/same_image/at_or_below_285/km", digits: -1) km away, a large natural cloud begins about #v("320", "other_days/same_image/at_or_below_270/km", digits: -1) km to the south, and #v("560", "other_days/same_image/as_cold_as_the_cloud/km", digits: -1) km to the east-southeast it is as cold as ours. Test 3 counts isolated cirrus whatever made it, also wind over mountains.

A fault of the instrument can be ruled out. The cloud spans #v("8", "summary/scan_lines") scan lines and #v("23", "observation/as_filed/samples_below_285") samples, and it shows in both channels. Low dust alone cannot explain it either, because nothing near the ground is as cold on such a day. Whatever we see was ice or debris high in the troposphere or above it.

= What would have proved us wrong

We listed these before the data were opened, though for the winds and the records we had a fair idea of the answer.

- A similar cloud upwind before the test. NOAA-6 shows none, and its last image before the test covers the whole area.
- Winds that cannot carry anything from ground zero to the cloud at any height. They can.
- Nature making such patches in such places in #f("10", "rules") % or more of the imagined tests. It was #v("1.0", "test3_placebo/primary/rate", scale: 100) %.
- Records that put all debris far above the cloud. We found none.

= Limitations

- It is one image. The pass before it is lost in a gap in the data, and we see nothing of the cloud farther downwind.
- The view is very slanted. The shape of the cloud is blurred, its length cannot be told from its depth, its place depends on its height, and the place may be off by about #f("10", "log") km.
- The cloud is fainter than expected. A thick cloud top above #f("12", "code") km would look as cold as the air there, #v("210", "summary/debris_12_to_18_km/coldest_air_k") to #v("217", "summary/debris_12_to_18_km/warmest_air_k") K, and fill many samples. The coldest sample reads #v("229.5", "observation/as_filed/t_min") K. So if this is the cloud of the test, it was already thin or broken up.
- The search was not blind. We looked at images of four Chinese tests, and this is the only one that showed a clear candidate. Dividing the odds by four allows for this. That the other three showed nothing clear is also a hint that such clouds are seen less often than we assume.
- One source that could speak for or against the claim is still missing. The Japanese weather satellite GMS-1 took an infrared picture of its whole side of the Earth every three hours. The Japan Meteorological Agency has scanned the films from April #f("1978", "msc53") to March #f("1981", "msc53") #c("msc53"). There should be pictures of Lop Nur from about two hours before the test and one hour after it. We have not seen them. Our rules for them are fixed: if they and NOAA-6 disagree, the result that is worse for the claim counts. Two others cannot help: by one account the American military had no working weather satellite between August 1980 and December 1982 #c("day"), and the colour scanner on Nimbus 7 did not look that far to the side #c("czcs").
- We made mistakes on the way: two wrong positions, a wrong temperature, a seam between two passes that we overlooked, so that Test 2 first came out as a pass, a rule for HIRS that did not work, a NOAA-6 image that lay about #f("20", "log") km too far west, a damaged image file that we did not notice, and two places where our program does not do exactly what our rule says. Checks found them, ours or those of the other sessions, and all are in the log. There may be more.

= How AI was used

This work was done almost entirely by an AI system. Claude, a model made by Anthropic, found the cloud while searching old satellite images for traces of Chinese tests, wrote the programs, chose the rules, searched the literature, ran the tests and wrote this text. Nine separate sessions of Claude checked the work. Three did a part of it again without our programs: the reading of the image, the count of natural clouds and the humidity. The other six looked for errors in the science, the sources, the history, the text and our answers to earlier points. They found wrong numbers, statements about our own work that were too kind, and points that we had dropped. All points and our answers are in REVIEW.md. No other session has read the text since the last corrections. The sessions that made this paper ran the same model, Claude Opus 5.6, so they may share the same blind spots. The Git history covers less than a day. Its entries carry only the author's name, but Claude made them. The author set the question, the conditions and the order of work, and decides what is published. No outside expert has reviewed it.

= Data and code

Everything is at #link(meta.repo). One command, rebuild.sh, computes every number and figure and builds this paper from the files in the repository. It compares the computed numbers in the text with the results, and all other numbers, dates and number words with tables that say where they come from. It cannot read the outside sources, and it cannot judge whether a sentence is true. The code is under the MIT licence and the text under CC BY 4.0. The satellite data come from NASA GES DISC, NOAA NCEI, CEDA and EUMETSAT, whose AVHRR record is under CC BY 4.0. This work contains modified Copernicus Climate Change Service information, 2026. Neither the European Commission nor ECMWF is responsible for any use that may be made of the Copernicus information or data it contains.

// REFERENCES
#pagebreak(weak: true)
#heading(numbering: none)[References]
#set text(7.6pt)
#set par(justify: false, leading: 0.44em, spacing: 0.48em)
#columns(2, gutter: 1.4em)[
  #for (i, r) in REFS.enumerate() [
    #block(above: 0.42em, breakable: false)[#grid(columns: (1.8em, 1fr), [#(i + 1).], [#r.text #link(r.url)])#label("ref" + str(i + 1))]
  ]
]
