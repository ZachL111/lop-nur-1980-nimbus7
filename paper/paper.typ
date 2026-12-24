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
#set page(paper: "a4", margin: (x: 2.1cm, top: 2.0cm, bottom: 2.0cm), numbering: "1", footer: context [
  #set text(8pt, fill: rgb("#666666"))
  Preprint, not peer reviewed #h(1fr) #counter(page).display()
])
#set text(font: "Libertinus Serif", size: 10.3pt, lang: "en")
#set par(justify: true, leading: 0.62em, spacing: 0.95em)
#set heading(numbering: "1.1")
#show heading.where(level: 1): it => block(above: 1.35em, below: 0.7em, text(13pt, weight: "bold", it))
#show heading.where(level: 2): it => block(above: 1.1em, below: 0.55em, text(10.8pt, weight: "bold", it.body))
#show figure.caption: it => block(width: 100%, align(left, text(9pt)[*#it.supplement #context it.counter.display(it.numbering).* #it.body]))
#show link: it => text(fill: rgb("#1b64be"), it)
#set table(stroke: none, inset: (x: 5pt, y: 4pt), align: left)
#set figure(gap: 0.7em, placement: auto)

#align(center)[
  #text(8.5pt, fill: rgb("#666666"))[Preprint, not peer reviewed #sym.dot.c #meta.date]
  #std.v(0.4em)
  #text(17pt, weight: "bold")[#meta.title]
  #std.v(0.3em)
  #text(11pt)[#meta.author]
  #linebreak()
  #text(9pt)[Code, data and history: #link(meta.repo)]
]
// BODY

#block(inset: (x: 1.2em, y: 0.6em))[
  #set text(9.8pt)
  *Abstract.* On the morning of #f("16", "rules") October 1980 China exploded a nuclear weapon in the air above Lop Nur. NASA's weather satellite Nimbus 7 passed #v("2 h 04 min", "summary/image_after_test") later. Its infrared image shows a small cloud #v("145", "summary/cloud_km") km from ground zero, alone in a clear sky and #v("73", "observation/patch/depth_k") K colder than the desert around it. Is it the cloud of the test? We fixed five tests, with their rules and the odds that each result carries, before we opened the data for them. The wind could have carried air from ground zero to the cloud. It fits best at a height of #v("11", "test1_wind/best/release_km") km, while the temperature of the cloud points to #v("9.5", "test1_wind/height_from_temperature/km") km. Another satellite, NOAA-6, passed #v("1 h 33 min", "summary/noaa6_second/before") before the test and shows no cold cloud upwind, but it shows only #v("78", "test2_version7/passes/1/areas/corrected/visible", scale: 100) % of the area, and our rule asks for #f("80", "rules") %. A news report two days later put the main cloud at #v("9.1", "test5_records/main_layer_km/0") to #v("12.2", "test5_records/main_layer_km/1") km. An ozone map of the next day neither helps nor hurts. The test that matters most asks how often nature puts such a cloud in such a place. It still waits for image files from NASA's archive. With an estimate from two other satellites in its place, the probability that this is the cloud of the test is about #v("95", "verdict/provisional/central", scale: 100) %, or #v("69", "verdict/provisional/least", scale: 100) % with the least favourable assumptions. One of our rules, for a second instrument on NOAA-6, turned out to be faulty. Taken exactly as written it fails the claim and gives #v("28", "verdict/provisional/hirs_rule_as_written/central", scale: 100) %. Until the missing test is done, our verdict is: undetermined.
]

= What happened that day

At #f("04:30", "upi17") UTC, half past noon in Beijing, China exploded a nuclear weapon in the air over its test site near Lop Nur. The US Energy Department announced it on the same day and put its strength between #f("200", "upi17") kilotons and #f("1", "upi17") megaton #c("upi17", "aecjp"). China confirmed it a day later in one line #c("upi17"). The United Nations committee on radiation counts it with #f("0.6", "unscear") megatons, and says that testing in the atmosphere ended in that year #c("unscear").

We use the time and place that Gupta computed from the arrival of seismic waves: #f("04:30:29.67", "gupta") UTC at #f("40.719", "gupta") N, #f("89.651", "gupta") E #c("gupta"). A second list gives a place #v("9", "test5_records/km_from_the_place_used/Carmichael and Williams 2026, Table 1") km away #c("carmichael"). The solution of the International Seismological Centre, from only #f("7", "isc") readings, lies #v("72", "test5_records/km_from_the_place_used/ISC Bulletin, event 637150") km to the north-east #c("isc"). We take Gupta's because he located this explosion together with the others at the site. His #v("6", "test5_records/other_air_bursts/count") other air bursts lie within #v("25", "test5_records/other_air_bursts/farthest_from_the_place_used_km") km of it. The nearest of them is #v("56", "test5_records/other_air_bursts/nearest_to_the_isc_place_km") km from the other solution.

We found no official or measured height of the burst. Later lists say #f("0.8", "carmichael") km #c("carmichael") and #f("8", "lipikhina") km #c("lipikhina") and do not say how they know. We found no published base and top of the cloud either. Two days later the news agency UPI wrote that the main cloud was at #f("30,000", "upi18") to #f("40,000", "upi18") feet, which is #v("9.1", "test5_records/main_layer_km/0") to #v("12.2", "test5_records/main_layer_km/1") km, with other debris lower and slower. The story does not say who had worked this out #c("upi18"). Aircraft later collected fresh debris in the stratosphere: over Poland on the #f("9", "kownacka")th day #c("kownacka"), over Michigan in December at #f("11.3", "lezberg") to #f("13.1", "lezberg") km #c("lezberg"), and over North America in the following April at up to #f("19.2", "eml405") km #c("eml405"). An average curve for the middle latitudes, drawn from older tests, puts the base of the cloud of a #f("0.6", "unscear") megaton explosion near #f("8.5", "telegadas") km and its top near #f("15", "telegadas") km #c("telegadas").

Nimbus 7 crossed the region twice around noon. The first pass would have reached it #v("20", "summary/pass_before_minutes_after_test") minutes after the explosion, but the file has a gap from #v("04:08", "summary/gap_start") to #v("04:54", "summary/gap_end") UTC. The second pass came at #f("06:34", "thirdata") UTC. It is the image that this paper is about.

As far as we could find, nobody has reported this cloud before. In #v("220", "test5_records/searches") searches in five languages we found no satellite picture and no satellite detection of this test. The clouds of other tests have been recorded from space. NASA's Nimbus 4 passed over one about three hours after the explosion and measured less ozone there than to the north and south #c("miller"). A second study with that satellite found little change after a test in the tropics #c("christie"), and a third one #c("bauer") we could not open. A web article of December 2026, not reviewed by outside experts, argues that the crew of Apollo 8 photographed the flash and the cloud of the Chinese test of #f("27", "apollo") December 1968 #c("apollo").

= Data

@tab-data lists what we used. The two Nimbus 7 files of that morning are in the repository unchanged. For everything else the repository holds small extracts, checksums and the programs that fetch the originals.

#figure(
  table(columns: (auto, 1fr, auto),
    table.hline(stroke: 0.8pt),
    [*Data*], [*What it is*], [*Used for*],
    table.hline(stroke: 0.4pt),
    [Nimbus 7 THIR #c("thirguide", "thirdata")], [Infrared scans at #f("11.5", "thirguide") and #f("6.7", "thirguide") µm, orbit by orbit], [The cloud, Tests 1 and 3],
    [ERA5 #c("era5", "era5data", "era5ncar")], [Hourly wind, temperature and humidity of the whole atmosphere, rebuilt by a weather model from the observations of the time], [Tests 1 to 4],
    [Weather balloons #c("igra")], [#v("8", "summary/balloon_stations") stations around Lop Nur], [Check of ERA5],
    [NOAA-6 AVHRR #c("patmosx", "patmosxdata", "patmosx7")], [Infrared image at #f("11", "patmosxdata") µm on a grid of #f("0.1", "patmosxdata") degree, versions #f("5.3", "patmosxdata") and #f("7", "patmosx7") of the PATMOS-x record], [Test 2],
    [NOAA-6 HIRS #c("hirsdata")], [Infrared sounder on the same satellite, at #f("11.1", "hirsdata") µm, coarser but with the full width of each pass], [Test 2],
    [AVHRR on other satellites #c("patmosxdata")], [The same record for October 1979, October 1980 and October 1981], [Second estimate for Test 3],
    [Nimbus 7 TOMS #c("tomsdata")], [Daily world maps of ozone], [Test 4],
    [Records of the time], [The sources of the section above, listed in the repository], [Test 5],
    [Ground height #c("tiles")], [Elevation on a grid of #f("0.04", "code") degree], [Reading the images],
    table.hline(stroke: 0.8pt),
  ),
  caption: [The data.],
) <tab-data>

= Method

== Reading the image

Nimbus 7 flew #f("955", "thirguide") km high and crossed the equator northward at local noon #c("thirguide"). Its infrared radiometer, THIR, scanned from side to side. At #f("11.5", "thirguide") µm it measured the temperature of the ground, or of the top of a cloud. Our cloud lies near the edge of the view, #v("70", "observation/corrected/view_zenith") degrees away from the vertical. There, one sample covers about #v("14", "summary/sample_km_along_track") by #v("43", "summary/sample_km_along_scan") km.

We wrote a new decoder from NASA's description of the files. Before the cloud can be put on a map, three things need care.

- Timing. The mirror and the clock that times the samples do not run in step. Each line starts up to #v("1.7", "observation/jitter/largest") samples off, in a pattern that repeats every four lines, and the clock starts again inside each line. A rule for this can be checked on the edge of the Earth's disc, which was not used to find it. There the scatter falls from #v("0.73", "observation/jitter/edge_scatter_as_stored") to #v("0.05", "observation/jitter/edge_scatter_with_rule") samples.
- Pointing. The positions written in the file are off. High ground is colder than low ground, so the image can be fitted to a terrain map, along the slanted line of sight and with the warmth of sunlit slopes. With #v("4,362", "observation/registration/samples") clear samples this moves the centre of the cloud #v("31", "observation/corrected/east_of_file_km") km east and #v("9", "observation/corrected/north_of_file_km") km north. Other choices in the fit move it by up to #v("7", "summary/largest_other_fit_km") km more.
- Slant. Seen from the side, a cloud top appears shifted away from the satellite. Here the shift is #v("2.8", "observation/corrected/parallax_km_per_km") km to the east for each km of height.

The cloud does not fill the samples, so even the coldest reading, #v("229.5", "observation/as_filed/t_min") K, is warmer than the cloud. The second channel, at #f("6.7", "thirguide") µm, lets us separate cloud from ground. Together they give #v("225", "observation/two_channel/kelvin") K, with a range of #v("223", "observation/two_channel/low95") to #v("227", "observation/two_channel/high95") K. In ERA5 the air above that place has this temperature at #v("9.5", "test1_wind/height_from_temperature/km") km (#v("9.2", "test1_wind/height_from_temperature/low_km") to #v("9.9", "test1_wind/height_from_temperature/high_km") km). For a top at that height the middle of the cloud was at #v("40.22", "summary/cloud_lat") N, #v("91.24", "summary/cloud_lon") E, which is #v("145", "summary/cloud_km") km from ground zero toward the east-southeast (@fig-map). At about the same hour on the days before and after, that place shows nothing of the kind, though on the #f("15", "rules")th there was scattered cloud (@fig-days).

#figure(image("../figures/fig1_cloud.png", width: 100%), caption: [The cloud in the Nimbus 7 image of #f("16", "rules") October 1980, #f("06:34", "thirdata") UTC, after the corrections. Dark is cold. The orange cross is ground zero. In b the orange dot is the true place of the cloud for a top at #f("9.5", "rules") km, and the short line shows how far the slanted view moves it.]) <fig-map>

#figure(image("../figures/fig2_days.png", width: 100%), caption: [The same place in all passes from #f("14", "rules") to #f("17", "rules") October 1980 that we hold and that show it. Times are UTC, dark is cold. The orange cross is ground zero, and the ellipse marks where the cloud appeared on the #f("16", "rules")th.]) <fig-days>

A separate Claude session decoded the raw file once more with its own programs. It had not seen our numbers, code or pictures. It confirms the time and the temperature, and the comparison showed an error of ours. The first version of our corrections lacked the clock inside the line, the slanted view of high ground and the sunlit slopes, and put the cloud #v("23", "summary/first_version_off_km") km too far west. We corrected it and ran every test again. No result changed its category. Both versions are in the repository. The two analyses now agree within #v("6", "summary/blind_centre_off_km") km. The other session finds almost the same cloud temperature, #v("226", "blind_reanalysis/top_temperature_k") K. It had no weather data of the day and used standard atmospheres, which put the top at #v("10.5", "blind_reanalysis/top_km") km (#v("9.9", "blind_reanalysis/top_low_km") to #v("11.2", "blind_reanalysis/top_high_km") km). In the air of that day, as ERA5 has it, this temperature lies at #v("9.4", "summary/blind_top_in_air_of_the_day_km") km. Among #v("12", "blind_reanalysis/patches_found") isolated cold patches over clear land in the whole orbit it ranks this cloud first. Two longer cloud groups with a little more contrast just missed its size limit. It was not fully blind: a text that it was started with named the question, and its first search rule missed the cloud, which lies near the edge of the view.

== Rules first, data second

For every test we wrote down what we expected if the cloud came from the test, what we expected if it was natural, the exact rules, and the odds that each result carries. This file, PREDICTIONS.md, was committed and sent to GitHub before the data were opened. Its later additions carry the time and say what was known. @tab-order shows the order of events.

#figure(
  table(columns: (1fr, auto, auto, auto),
    table.hline(stroke: 0.8pt),
    [*Test*], [*Rules on GitHub*], [*Data opened*], [*Result committed*],
    table.hline(stroke: 0.4pt),
    ..json("../results/timeline.json").rows.map(r => (r.name, r.on_github, r.opened, r.result)).flatten(),
    table.hline(stroke: 0.8pt),
  ),
  caption: [Order of events, in UTC on #f("24", "rules") December 2026. The times of the rules are from the clock of GitHub, those of the data from the downloaded files or the program that opened them, and those of the results from the Git history. The moisture limit follows from the images of Test 3 and waits with them.],
) <tab-order>

== Finding cold patches

One program looks for cold patches in every image, with the same settings for this cloud and for all others. It puts the image on a #f("10", "rules") km grid, corrects for the height of the ground and compares every cell with the clear surroundings within #f("150", "rules") km. A patch is a connected group of cells at least #f("15", "rules") K colder than that, with a core at least #f("30", "rules") K colder and an area of #f("500", "rules") to #f("30,000", "rules") km². It is isolated if at least #f("95", "rules") % of a ring #f("20", "rules") to #f("60", "rules") km around it is clear. We also report a looser version that asks for #f("80", "rules") %.

By this measure our cloud covers #v("6,700", "observation/patch/area_km2") km², its core is #v("73", "observation/patch/depth_k") K colder than its surroundings, and #v("100", "observation/patch/ring_clear", scale: 100) % of the ring is clear.

== From tests to a probability

The odds start from one question: how much more likely is such a patch, in such a place, if it came from the test than if it did not?

- If it came from the test, the cloud must still be visible after two hours. We assume a chance of #f("0.3", "rules"), and #f("0.1", "rules") in the least favourable case. It must also lie in the area where the wind takes it, which holds #f("90", "rules") % of the predictions.
- If it did not, nature must have put an isolated cold patch into the same area by chance. Test 3 measures how often that happens.

Our cloud does lie in its own area, and even in the smallest area that holds #v("50", "real_case/smallest_share_that_holds_it", scale: 100) % of the predictions. The odds are then multiplied by a ratio for the moisture of the air (Test 1), for a faint cool strip in the image (Test 1), for the image before the test (Test 2) and for ozone (Test 4), if it says anything. In the least favourable case every ratio that helps the claim is replaced by its square root, every ratio that hurts it stays, and the hit rate of Test 3 is replaced by its upper limit. All ratios were fixed beforehand and are listed in PREDICTIONS.md.

The verdict follows from a scale. Confirmed needs #f("99", "rules") % with the central values, #f("90", "rules") % with the least favourable ones, and Tests 1, 2 and 3 passed. Supported needs #f("90", "rules") % with the central values and no failed test. Refuted means #f("10", "rules") % or less. Everything else is undetermined.

= Results, test by test

#figure(
  table(columns: (auto, auto, 1fr),
    table.hline(stroke: 0.8pt),
    [*Test*], [*Result*], [*Key number*],
    table.hline(stroke: 0.4pt),
    ..csv("../results/scorecard.csv").slice(1).map(r => ([#r.at(0). #r.at(1)], [*#r.at(2)*], r.at(3))).flatten(),
    table.hline(stroke: 0.8pt),
  ),
  caption: [Scorecard, filled in from the results files. DU means Dobson units.],
) <tab-score>

== Test 1: the air

We released air above ground zero at every half kilometre from #f("3", "rules") to #f("18", "rules") km and followed it in the ERA5 winds until the image was taken (@fig-wind). Of the heights from #f("8", "rules") to #f("11", "rules") km, where our rule looks, #v("11", "test1_wind/best/release_km") km fits best. Air from there ends #v("26", "test1_wind/best/miss_km") km from the cloud, or #v("1.2", "test1_wind/best/sigma") sigma, where one sigma is our estimate of the combined error of the winds, the start and the image: #f("22.6", "rules") km east to west and #f("21.7", "rules") km north to south. One of these heights must be within #f("2", "rules") sigma, so by our rule the wind fits.

The fit has a weak side. The temperature of the cloud points to #f("9.5", "rules") km, and air from that height misses the cloud by #v("58", "summary/wind_9.5/miss_km") km, or #v("2.5", "summary/wind_9.5/sigma") sigma. Even at #f("10", "rules") km, just above the range that the temperature allows, the miss is #v("2.1", "summary/wind_10/sigma") sigma. So the wind asks for a higher cloud than the temperature does. This counts against the claim, although no rule of ours captures it. The section on the verdict says what it would do to the odds. If the ice or dust in the cloud is very fine, the cloud lies higher than our method says, and that could close the gap. We cannot show that it was. Air from above #f("15", "rules") km would fit as well, but a thick cloud up there would look much colder: the coldest air of that profile has #v("211", "test1_wind/height_from_temperature/coldest_air_k") K, at #v("14.9", "test1_wind/height_from_temperature/coldest_air_km") km.

The shape would fit too. With the blur removed, the other session finds a streak #v("150", "blind_reanalysis/length_km") km long and #v("48", "blind_reanalysis/width_km") km wide, drawn out toward #v("103", "blind_reanalysis/bearing_deg") degrees and coldest near its eastern end. In the winds of that day, debris from #f("8", "log") to #f("12", "log") km would lie along a line #v("109", "summary/debris_line_8_to_12_km/length_km") km long toward #v("100", "summary/debris_line_8_to_12_km/bearing") degrees, with its highest part in the east. But the same winds draw out cirrus, and we noticed this only after the tests, so we do not count it.

A fit with the wind is also weaker evidence than it looks. Winds blow in some direction every day, and a natural cloud drifts with them as well. Test 3 measures how often a natural cloud would fit equally well, so the wind does not count a second time.

ERA5 already contains the balloon data of that day. Its winds differ from #v("93", "check_balloons/layer_200_400/winds") balloon winds between #f("200", "log") and #f("400", "log") hPa by #v("2.1", "check_balloons/layer_200_400/rms_u") m/s per component. We had assumed #f("2.5", "rules") m/s.

#figure(image("../figures/fig3_wind.png", width: 100%), caption: [Predicted against observed position. a: where ERA5 carries air that starts above ground zero at the heights given in km. The orange dot is the cloud. b: distance between prediction and cloud for each height, in units of the expected error.]) <fig-wind>

The moisture of the air is the more important half of this test. Natural ice cloud needs moist air. The limit between moist and too dry is to be measured on natural patches in the images of Test 3, so this half waits for the same files. We have not looked at ERA5’s humidity at the cloud, so that the limit cannot be bent to fit. ERA5’s humidity may be biased, which is why the limit comes from real clouds in the same data. Saturation over ice is computed after Murphy and Koop #c("murphy").

One detail of the image speaks against the claim, and we made a rule for it in advance. A faint strip, #v("2", "summary/strip_kelvin") K cooler than its sides, runs from the cloud over ground zero and #f("20", "rules") to #f("40", "rules") km beyond it, against the wind at the height of the cloud. Low dust could do this only if the wind near the ground blew the other way. In ERA5 the lowest air does move #v("30", "summary/lowest_air_km") km toward the west-northwest, where the strip is. But in our calculation only #v("9.3", "test1_wind/strip/share_upwind", scale: 100) % of the low debris would appear there, just short of the #f("10", "rules") % that the rule asks for. The odds are therefore multiplied by #v("0.6", "test1_wind/strip/ratio").

== Test 2: before the test

This is the most direct test. A natural cloud should have been there before the explosion, farther upwind. The cloud of the test could not.

NOAA-6 passed at #v("01:17", "test2_version7/passes/0/pass_time") and #v("02:57", "test2_version7/passes/1/pass_time") UTC. We followed the cloud backward with the ERA5 winds to find where it would have been at each time if it was natural. The first version of these areas was committed before we opened any NOAA-6 image. After the correction of the position they were computed again by the same rule. For the second pass the area covers #v("57,500", "test2_version7/passes/1/areas/corrected/area_km2", digits: -2) km².

#figure(image("../figures/fig4_before.png", width: 100%), caption: [NOAA-6 on the morning of the test. The orange line encloses the area where the cloud would have been, had it been natural. The public record joins the passes, so each shows only a part of its area. The black ring marks where the cloud appeared later, the orange cross is ground zero.]) <fig-before>

The area holds no cold patch (@fig-before). The greatest contrast in it is #v("8", "test2_version7/passes/1/areas/corrected/greatest_contrast") K, against #v("73", "observation/patch/depth_k") K for our cloud. The public record joins neighbouring passes, so one pass shows only a part of its area. We used two versions of the record, which join the passes at different places. Together they show #v("78", "test2_version7/passes/1/areas/corrected/visible", scale: 100) % of the area of the second pass. The rule asks for #f("80", "rules") %, so the result is unclear.

We do not bend the rule, but two numbers help to judge it. For the first, wrong position of the cloud the same rule would have given #v("85", "test2_version7/passes/1/areas/first/visible", scale: 100) % and a pass. And of all the paths along which our calculation lets a natural cloud arrive, #v("99", "test2_version7/paths_seen_clear/corrected", scale: 100) % were seen clear in at least one of the two passes. This second number was not planned, and it does not enter the odds.

Our first run of this test gave a pass by mistake, because it overlooked that the record joins two passes. We found the error on a map of the scan times. The wrong result is still in the Git history.

A second instrument on the same satellite, the sounder HIRS, records the full width of each pass. By bad luck it was calibrating itself for three lines just as it crossed the middle of the area. Where it did look, the ground was warm, #v("284", "test2_hirs/passes/1/coldest_k") to #v("287", "test2_hirs/passes/1/warmest_k") K. The rule we had written for HIRS did not foresee such a gap. Its limit for a cold patch shrank to #v("0.4", "test2_hirs/passes/1/rules/as_written/patch_from_k") K, and warm desert counted as cloud, so the rule as written gives a fail. With the limit that follows from the number we had written down beforehand, #v("11", "test2_hirs/passes/1/rules/corrected/patch_from_k") K, there is no cold patch, and the result is unclear. We use the corrected limit and give the verdict for both.

The original file of the second pass holds its full width. NOAA and EUMETSAT give it out to registered users. It would show the whole area and, by our rules, replace this result.

In the evening, at #v("12:37", "summary/evening/time") UTC, NOAA-6 had a clear view of the place where the wind would have carried the cloud, about #v("510", "summary/evening/km_from_ground_zero", digits: -1) km from ground zero. No separate cold patch was left there, only the edge of a larger cloud field.

== Test 3: how often nature fools us

For every pass over the region in October 1979, October 1980 and October 1981 we imagine a test, at ground zero and at #f("20", "rules") other places in the deserts of the region, fired as long before the image as the real one. The same program then predicts where the cloud should be and looks for an isolated cold patch there. Every hit is a natural cloud that would have fooled us. China fired nothing into the air in October 1979 or October 1981.

This test has no data yet. It needs a list of #f("155", "rules") Nimbus 7 files, which NASA gives out after a free login. We hold only the two of #f("16", "rules") October #f("1980", "rules"). Without its hit rate the odds cannot be worked out by our rules.

Meanwhile there is a second estimate, with rules that were fixed before its images were opened. It runs the same program on images of two NOAA satellites that also passed after noon, TIROS-N in October 1979 and NOAA-7 in October 1981 (@fig-placebo). In #v("678", "extra_avhrr/sharp/afternoon/trials") imagined tests in clear scenes, a natural patch lay in the predicted area #v("8", "extra_avhrr/sharp/afternoon/hits") times. That is #v("1.2", "extra_avhrr/sharp/afternoon/rate", scale: 100) %, with an upper limit of #v("2.7", "extra_avhrr/sharp/afternoon/upper95", scale: 100) % at #f("95", "rules") % confidence. The coldest of the eight was #v("64", "extra_avhrr/sharp/afternoon/deepest") K colder than its surroundings, so nature can come close to our cloud. We looked at all eight images. They show natural clouds, most of them small pieces near the edge of a larger cloud field. With the looser definition of isolation the rate is #v("4.0", "extra_avhrr/sharp/afternoon_loose/rate", scale: 100) %.

This estimate stands beside Test 3 and cannot replace it, because these satellites see finer detail than THIR. Blurred to the resolution of THIR, the same images give #v("0.9", "extra_avhrr/blurred/afternoon/rate", scale: 100) %. The predicted areas are of like size: #v("20,000", "summary/trial_area_km2", digits: -2) km² on average in these trials, #v("21,600", "summary/real_area_km2") km² for the real image.

#figure(image("../figures/fig5_placebo.png", width: 100%), caption: [The second estimate of how often nature fools us, from other satellites. a: share of imagined tests with a natural patch in the predicted area. The dot is the measured rate, the bar reaches to the upper limit. The vertical lines are the limits of the rule for Test 3. b: all isolated cold patches in the images of TIROS-N and NOAA-7, against the cloud of #f("16", "rules") October 1980.]) <fig-placebo>

== Test 4: ozone on the next day

The heat of a nuclear fireball turns air into nitrogen oxides, about #f("0.8", "gilmore") times #f("10", "gilmore")#super[#f("32", "gilmore")] molecules per megaton #c("gilmore"), and its radiation makes ozone #c("johnston"). An ice cloud does neither. The two studies with Nimbus 4 do not agree on whether this shows in the ozone above a cloud #c("miller", "christie"). Nimbus 7 also carried TOMS, which mapped ozone every day. It did not see our cloud on the #f("16", "rules")th, because it scanned only to #f("51", "tomsguide") degrees #c("tomsguide"), but it passed over the region downwind on the #f("17", "rules")th.

Before opening any ozone map we computed where the debris would be by then, an area of #v("638,000", "test4_prediction/cloud_8_12_km/area_km2", digits: -3) km² centred near #v("37.6", "test4_prediction/cloud_8_12_km/centre_lat") N, #v("109.6", "test4_prediction/cloud_8_12_km/centre_lon") E, and how strong the signal should be, using measured absorption of both gases #c("atlas"). The answer was sobering: at most #v("0.9", "test4_ozone/cloud_8_12_km/largest_expected") Dobson units averaged over the area. The natural noise is #v("6.3", "test4_ozone/cloud_8_12_km/noise") units. The measured difference is #v("8.8", "test4_ozone/cloud_8_12_km/difference_17") units, or #v("1.4", "test4_ozone/cloud_8_12_km/sigma_17") times the noise. The test is neutral, as we had expected.

== Test 5: the records of the time

The first section lists what the records say. By our rule the test is passed: a story printed two days after the test puts the main cloud at #v("9.1", "test5_records/main_layer_km/0") to #v("12.2", "test5_records/main_layer_km/1") km, the times agree within a minute, a second published place is close to the one we use, and no record puts all debris above our cloud.

It is a soft pass. The story does not name the origin of its heights. The aircraft found their debris from #v("11.3", "test5_records/lowest_sampled_km") km up, and mostly in the stratosphere. UNSCEAR places #f("0.39", "unscear") of the #f("0.5", "unscear") megatons of fission there, by calculation #c("unscear"). Nothing is recorded about the first hours. So the records allow our cloud to be the lower part of the real one, and they do not show it. A report from Livermore, whose emergency centre followed the debris for ten days, only says that it entered the upper troposphere and lower stratosphere #c("dickerson"). Test 5 does not enter the odds.

== The verdict

Test 3 and the moisture half of Test 1 have no data yet, so our rules allow only one verdict for now: undetermined.

We can say where the odds stand (@tab-odds). With the hit rate of the other satellites, and without the moisture, the probability is #v("95", "verdict/provisional/central", scale: 100) % with the central values and #v("69", "verdict/provisional/least", scale: 100) % with the least favourable ones. The missing moisture result will move this up or down.

#figure(
  table(columns: (1fr, auto, auto),
    table.hline(stroke: 0.8pt),
    [*Provisional probability that the cloud is from the test*], [*Central*], [*Least favourable*],
    table.hline(stroke: 0.4pt),
    [Moisture of the air left out], [#v("95", "verdict/provisional/rows/2/central", scale: 100) %], [#v("69", "verdict/provisional/rows/2/least", scale: 100) %],
    [If the air turns out to have been too dry for cirrus], [#v("99", "verdict/provisional/rows/0/central", scale: 100) %], [#v("83", "verdict/provisional/rows/0/least", scale: 100) %],
    [If the air turns out to have been moist enough], [#v("87", "verdict/provisional/rows/1/central", scale: 100) %], [#v("44", "verdict/provisional/rows/1/least", scale: 100) %],
    [With the HIRS rule exactly as we first wrote it, moisture left out], [#v("28", "verdict/provisional/hirs_rule_as_written/central", scale: 100) %], [#v("4", "verdict/provisional/hirs_rule_as_written/least", scale: 100) %],
    table.hline(stroke: 0.8pt),
  ),
  caption: [The odds as they stand, with the hit rate of the second estimate. They are not a verdict: neither confirmed nor supported can be reached before Test 3 has its data.],
) <tab-odds>

The assumption that matters most is the chance that such a cloud can still be seen after two hours. If it is #f("0.1", "rules") instead of #f("0.3", "rules"), and nothing else changes, #v("95", "verdict/provisional/central", scale: 100) % becomes #v("84", "verdict/provisional/one_at_a_time/chance that such a cloud still shows after two hours/probability", scale: 100) %. The upper limit of the hit rate alone gives #v("90", "verdict/provisional/one_at_a_time/how often nature makes such a patch (Test 3)/probability", scale: 100) %, and the looser definition of isolation #v("85", "verdict/provisional/reported_only/loose_isolation/central", scale: 100) %. Two points are left out of the odds, one on each side. The first would raise them. Only #v("4", "verdict/provisional/reported_only/depth_counted/as_deep_as_60K") of the #v("52", "verdict/provisional/reported_only/depth_counted/natural_patches") isolated natural patches in those images are #f("60", "rules") K or more colder than their surroundings. If the depth of our cloud counted, the probability would be #v("99", "verdict/provisional/reported_only/depth_counted/central", scale: 100) %. We do not count it, because nobody knows how cold a test cloud looks after two hours. The second would lower them, and we thought of it only after the tests. The cloud lies where the wind carries air from #v("11", "test1_wind/best/release_km") km, not where it carries air from the height that the temperature gives. If the place had to fit that height, the probability would be #v("86", "verdict/provisional/reported_only/place_at_the_height_of_its_temperature/central", scale: 100) %, or #v("41", "verdict/provisional/reported_only/place_at_the_height_of_its_temperature/least", scale: 100) % in the least favourable case.

= Other explanations

Natural cirrus is the main rival. There was high cloud in the region: in the same image a large natural cloud shield begins about #v("260", "observation/isolation/nearest_below_270", digits: -1) km from ours. Isolated pieces of cirrus do occur, and Test 3 counts them whatever made them, including clouds formed by wind over mountains.

A fault of the instrument can be ruled out. The cloud spans #v("8", "summary/scan_lines") scan lines and #v("23", "observation/as_filed/samples_below_285") samples, and it shows in both channels.

Low dust alone cannot explain it. Nothing near the ground is as cold as #v("225", "observation/two_channel/kelvin") K on such a day. Whatever we see was ice or debris high in the troposphere.

= What would have proved us wrong

We listed these before we looked.

- A similar cloud upwind before the test. NOAA-6 shows none in the part that it covers.
- Winds that cannot carry anything from ground zero to the cloud at any height. They can, at #v("10.5", "summary/within_2_sigma_from") to #v("12", "summary/within_2_sigma_to") km.
- Nature making such patches in such places in #f("10", "rules") % or more of the imagined tests. This is still open for THIR. On two other satellites it happened in #v("1.2", "extra_avhrr/sharp/afternoon/rate", scale: 100) % of them.
- Records that put all debris far above the cloud. We found none, but the measured debris was mostly higher.

= Limitations

- It is one image. The pass before it is lost in a gap in the data, and we see nothing of the cloud farther downwind.
- The view is very slanted, so the shape of the cloud is blurred and its place depends on its height.
- The height is a puzzle. A cloud from several hundred kilotons should reach well above #f("10", "rules") km. The wind would have carried debris from #f("12", "code") to #f("18", "code") km to places that the image would show within #v("65", "summary/debris_12_to_18_km/farthest_km") km of the middle of our cloud, over its eastern half. A thick cloud top up there would look as cold as the air around it, #v("210", "summary/debris_12_to_18_km/coldest_air_k") to #v("217", "summary/debris_12_to_18_km/warmest_air_k") K. The coldest that we see is #v("225", "observation/two_channel/kelvin") K. So if this is the cloud of the test, its upper part was already thin, and we see its lower part or ice that formed there.
- The wind fits best #v("1.5", "summary/wind_minus_temperature_km") km above the height that the temperature suggests.
- The chance that such a cloud can still be seen after two hours is our assumption. No measurement backs it.
- The search was not blind. We looked at images of four Chinese tests, and this is the only one that showed a clear candidate. If the odds are divided by four for this, the provisional probability falls from #v("95", "verdict/provisional/central", scale: 100) to #v("83", "verdict/provisional/reported_only/four_tests_looked_at/central", scale: 100) %.
- We made mistakes on the way: a seam between two passes that we overlooked, a rule for HIRS that did not work, a cloud position that was #v("23", "summary/first_version_off_km") km off, and a NOAA-6 image that lay about #f("20", "log") km too far west and #f("15", "log") km too far south. All were found by checks and corrected, and the log is in the repository. There may be more.

= How AI was used

This work was done almost entirely by an AI system. Claude, a model made by Anthropic, found the cloud while searching old satellite images for traces of Chinese tests. Other sessions of Claude checked that finding, wrote the programs, chose the rules, searched the literature, ran the tests and wrote this text. One session analysed the image again from the raw file with its own programs. Two others were told to find what is wrong with the finished repository, one in its science, the other in its history, sources and files. Their points and our answers are in REVIEW.md. The sessions that made this paper ran the model Claude Opus 5.6. All sessions share the same training, so they may share the same blind spots. The author set the question, the conditions and the order of work, and decides what is published. No outside expert has reviewed any of this.

= Data and code

Everything is at #link(meta.repo). One command, rebuild.sh, computes every number and figure and builds this paper from the files in the repository, and compares every number in the text with the computed results. The code is under the MIT licence and the text under CC BY 4.0. The satellite data come from NASA GES DISC, NOAA NCEI and CEDA. This work contains modified Copernicus Climate Change Service information, 2026. Neither the European Commission nor ECMWF is responsible for any use that may be made of the Copernicus information or data it contains.

// REFERENCES
#heading(numbering: none)[References]
#set text(9pt)
#set par(justify: false, spacing: 0.6em)
#for (i, r) in REFS.enumerate() [
  #block(above: 0.55em)[#grid(columns: (1.8em, 1fr), [#(i + 1).], [#r.text #link(r.url)])#label("ref" + str(i + 1))]
]
