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

#set document(title: meta.title, author: meta.author)
#set page(paper: "a4", margin: (x: 2.1cm, top: 2.0cm, bottom: 2.0cm), numbering: "1", footer: context [
  #set text(8pt, fill: rgb("#666666"))
  Preprint, not peer reviewed #h(1fr) #counter(page).display()
])
#set text(font: "Libertinus Serif", size: 10.3pt, lang: "en")
#set par(justify: true, leading: 0.62em, spacing: 0.85em)
#set heading(numbering: "1.1")
#show heading.where(level: 1): it => block(above: 1.35em, below: 0.7em, text(13pt, weight: "bold", it))
#show heading.where(level: 2): it => block(above: 1.1em, below: 0.55em, text(10.8pt, weight: "bold", it.body))
#show figure.caption: it => block(width: 100%, align(left, text(9pt)[*#it.supplement #context it.counter.display(it.numbering).* #it.body]))
#show link: it => text(fill: rgb("#1b64be"), it)
#set table(stroke: none, inset: (x: 5pt, y: 4pt), align: left)
#set figure(gap: 0.7em)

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
  *Abstract.* On the morning of #f("16", "rules") October 1980 China tested a nuclear weapon in the air above Lop Nur. NASA's weather satellite Nimbus 7 passed #v("2 h 04 min", "summary/image_after_test") later. Its infrared image shows a small cloud #v("129", "summary/cloud_km") km from ground zero, alone in a clear sky and #v("73", "observation/patch/depth_k") K colder than the desert around it. Is it the cloud of the test? We fixed five tests, with the rules for passing and failing and the odds that each result carries, before we opened the data for them. The wind fits: air from above ground zero comes within #v("16", "test1_wind/best/miss_km") km of the cloud. Another satellite, NOAA-6, passed #v("93", "test2_before/passes/1/minutes_before_test") minutes before the test. The public record of its image shows half of the area where a natural cloud would have been, and that half was clear. An ozone map of the next day neither helps nor hurts. #todo[the rate of natural look-alikes, the moisture of the air and the final probability need NASA image files that have not been downloaded yet.]
]

= What happened that day

#todo[this section is written once the literature search is complete.]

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
    [NOAA-6 AVHRR #c("patmosx", "patmosxdata")], [Infrared image at #f("11", "patmosxdata") µm, on a grid of #f("0.1", "patmosxdata") degree, version #f("5.3", "patmosxdata") of the PATMOS-x record], [Test 2],
    [NOAA-6 HIRS #c("hirsdata")], [Infrared sounder on the same satellite, at #f("11.1", "hirsdata") µm, coarser but with the full width of each pass], [Test 2],
    [Nimbus 7 TOMS #c("tomsdata")], [Daily world maps of ozone], [Test 4],
    [Reports of the time], [Newspapers, government and scientific reports, listed under Test 5], [Test 5],
    table.hline(stroke: 0.8pt),
  ),
  caption: [The data.],
) <tab-data>

= Method

== Reading the image

Nimbus 7 flew #f("955", "thirguide") km high and crossed the equator northward at local noon #c("thirguide"). Its infrared radiometer, THIR, scanned from side to side. At #f("11.5", "thirguide") µm it measured the temperature of the ground, or of the top of a cloud. Our cloud lies near the edge of the view, #v("70", "observation/corrected/view_zenith") degrees away from the vertical. There, one sample covers about #v("14", "summary/sample_km_along_track") by #v("42", "summary/sample_km_along_scan") km.

We wrote a new decoder from NASA's description of the files. Three things had to be corrected before the cloud could be put on a map.

- Shaking lines. One scan line in every four is displaced, by #v("1.4", "summary/jitter_samples") samples. We measured this at the edge of the Earth's disc and took it out.
- Pointing. The positions written in the file are off. High ground is colder than low ground, so the image can be fitted to a terrain map. The best fit, from #v("4,365", "observation/registration/samples") clear samples, moves the image #v("28", "observation/registration/km_east_at_cloud") km east at the cloud (standard error #v("3", "observation/registration/km_east_sd") km) and #v("2.9", "observation/registration/north_km") km north.
- Slant. Seen from the side, a cloud top appears shifted away from the satellite. Here the shift is #v("2.73", "observation/corrected/parallax_km_per_km") km to the east for each km of height.

The cloud does not fill the samples, so even the coldest reading, #v("229.5", "observation/as_filed/t_min") K, is warmer than the cloud. The second channel, at #f("6.7", "thirguide") µm, lets us separate cloud from ground. Together they give #v("225", "observation/two_channel/kelvin") K, with a range of #v("223", "observation/two_channel/low95") to #v("227", "observation/two_channel/high95") K. In ERA5 the air above that place has this temperature at #v("9.5", "test1_wind/height_from_temperature/km") km (#v("9.2", "test1_wind/height_from_temperature/low_km") to #v("9.9", "test1_wind/height_from_temperature/high_km") km). For a top at that height the middle of the cloud was at #v("40.17", "summary/cloud_lat") N, #v("90.99", "summary/cloud_lon") E, which is #v("129", "summary/cloud_km") km from ground zero toward the east-southeast (@fig-map).

#figure(image("../figures/fig1_cloud.png", width: 100%), caption: [The cloud in the Nimbus 7 image of #f("16", "rules") October 1980, #f("06:34", "thirdata") UTC, after the corrections. Dark is cold. The orange cross is ground zero. In b the orange dot is the true place of the cloud for a top at #f("9.5", "rules") km, and the short line shows how far the slanted view moves it.]) <fig-map>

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
  caption: [Order of events, in UTC on #f("24", "rules") December #f("2026", "rules"). The times of the rules are from the clock of GitHub, those of the data from the downloaded files, and those of the results from the Git history.],
) <tab-order>

== Finding cold patches

One program looks for cold patches in every image, with the same settings for this cloud and for all others. It puts the image on a #f("10", "rules") km grid, corrects for the height of the ground and compares every cell with the clear surroundings within #f("150", "rules") km. A patch is a connected group of cells at least #f("15", "rules") K colder than that, with a core at least #f("30", "rules") K colder and an area of #f("500", "rules") to #f("30,000", "rules") km². It is isolated if at least #f("95", "rules") % of a ring #f("20", "rules") to #f("60", "rules") km around it is clear. We also report a looser version that asks for #f("80", "rules") %.

By this measure our cloud covers #v("5,800", "observation/patch/area_km2") km², its core is #v("73", "observation/patch/depth_k") K colder than its surroundings, and #v("100", "observation/patch/ring_clear", scale: 100) % of the ring is clear.

== From tests to a probability

The odds start from one question: how much more likely is such a patch, in such a place, if it came from the test than if it did not?

- If it came from the test, the cloud must still be visible after two hours. We assume a chance of #f("0.3", "rules"), and #f("0.1", "rules") in the least favourable case. It must also lie in the area where the wind takes it, which holds #f("90", "rules") % of the predictions.
- If it did not, nature must have put an isolated cold patch into the same area by chance. Test 3 measures how often that happens.

The odds are then multiplied by a ratio for the moisture of the air (Test 1), for a faint cool strip in the image (Test 1), for the image before the test (Test 2) and for ozone (Test 4), if it says anything. In the least favourable case every ratio that helps the claim is replaced by its square root, every ratio that hurts it stays, and the hit rate of Test 3 is replaced by its upper limit. All ratios were fixed beforehand and are listed in PREDICTIONS.md.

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
  caption: [Scorecard. The table is filled in from the results files.],
) <tab-score>

== Test 1: the air

We released air above ground zero at every half kilometre from #f("3", "rules") to #f("18", "rules") km and followed it in the ERA5 winds until the image was taken (@fig-wind). Air from #v("11", "test1_wind/best/release_km") km ends #v("16", "test1_wind/best/miss_km") km from the cloud, or #v("0.7", "test1_wind/best/sigma") sigma, where one sigma is our estimate of the combined error of the winds, the start and the image, about #f("22", "rules") km. Air from #v("9.5", "summary/within_2_sigma_from") to #v("11.5", "summary/within_2_sigma_to") km passes within #f("2", "rules") sigma. At #f("9.5", "rules") km, the height that the temperature suggests, the miss is #v("35", "summary/wind_9.5/miss_km") km (#v("1.6", "summary/wind_9.5/sigma") sigma). By our rule the wind fits.

This is weaker evidence than it looks. Winds blow in some direction every day, and a natural cloud drifts with them as well. Test 3 measures how often a natural cloud would fit equally well, so the wind does not count a second time.

ERA5 already contains the balloon data of that day. Its winds differ from #v("93", "check_balloons/layer_200_400/winds") balloon winds between #f("200", "rules") and #f("400", "rules") hPa by #v("2.1", "check_balloons/layer_200_400/rms_u") m/s per component. We had assumed #f("2.5", "rules") m/s.

#figure(image("../figures/fig3_wind.png", width: 100%), caption: [Predicted against observed position. a: where ERA5 carries air that starts above ground zero at the heights given in km. The orange dot is the cloud. b: distance between prediction and cloud for each height, in units of the expected error.]) <fig-wind>

The moisture of the air is the more important half of this test. Natural ice cloud needs moist air. #todo[the limit between moist and too dry is measured on natural patches of the Test 3 images. ERA5's humidity at the cloud has not been looked at, so that the limit cannot be bent to fit.]

One detail speaks against the claim, and we made a rule for it in advance. A faint strip, #v("4", "summary/strip_kelvin") K cooler than its sides, runs from the cloud over ground zero and #f("20", "rules") to #f("40", "rules") km beyond it, against the wind at the height of the cloud. Low dust could do this only if the wind near the ground blew the other way. In ERA5 the lowest air does move #v("30", "summary/lowest_air_km") km toward the west-northwest, where the strip is. But in our calculation only #v("9.3", "test1_wind/strip/share_upwind", scale: 100) % of the low debris would appear there, just short of the #f("10", "rules") % that the rule asks for. The odds are therefore multiplied by #v("0.6", "test1_wind/strip/ratio").

== Test 2: before the test

This is the most direct test. A natural cloud should have been there before the explosion, farther upwind. The cloud of the test could not.

NOAA-6 passed at #v("01:17", "test2_before/passes/0/pass_time") and #v("02:57", "test2_before/passes/1/pass_time") UTC. We followed the cloud backward with the ERA5 winds to find where it would have been at each time if it was natural. That search area was committed before we opened any NOAA-6 image. For the second pass it covers #v("53,000", "test2_before/passes/1/area_km2", digits: -3) km².

#figure(image("../figures/fig4_before.png", width: 100%), caption: [NOAA-6 on the morning of the test. The orange line encloses the area where the cloud would have been, had it been natural. The public record joins the two passes, so each shows only a part of its area. The circle marks where the cloud appeared later.]) <fig-before>

The area holds no cold patch. The greatest contrast is #v("14", "summary/noaa6_greatest_contrast") K, against #v("73", "observation/patch/depth_k") K for our cloud. But the record that is open to the public joins neighbouring passes, and the seam runs through the area (@fig-before). The second pass shows #v("50", "test2_before/passes/1/seen", scale: 100) % of it. The rule asks for #f("80", "rules") %, so the result is unclear. Our first run of this test overlooked the seam and gave a pass. We found the error on a map of the scan times and corrected it. The wrong result is still in the Git history.

A second instrument on the same satellite, the sounder HIRS, records the full width of each pass. By bad luck it was calibrating itself for three lines just as it crossed the middle of the area. Where it did look, the ground was warm, #v("280", "test2_hirs/passes/1/coldest_k") to #v("287", "test2_hirs/passes/1/warmest_k") K. The rule we had written for HIRS did not foresee such a gap. Its limit for a cold patch shrank to #v("0.5", "test2_hirs/passes/1/rules/as_written/patch_from_k") K, and warm desert counted as cloud, so the rule as written gives a fail. With the limit that follows from the number we had written down beforehand, #v("11", "test2_hirs/passes/1/rules/corrected/patch_from_k") K, there is no cold patch, and the result is unclear. We use the corrected rule and give the verdict for both.

Taken together, the two instruments would have shown a cloud like ours at #v("79", "test2_hirs/passes/1/places/either", scale: 100) % of the places where it could have been at #v("02:57", "test2_before/passes/1/pass_time") UTC. They show nothing. This number was not part of the rules and does not enter the odds. The original file of the pass, which NOAA delivers on order, would show the whole area. #todo[the order for this file.]

In the evening, at #v("12:37", "summary/evening/time") UTC, NOAA-6 had a clear view of the place where the wind would have carried the cloud. No compact cold patch was left.

== Test 3: how often nature fools us

#todo[this test needs more Nimbus 7 files, which NASA gives out after a free login.] For every pass over the region in October #f("1979", "rules"), #f("1980", "rules") and #f("1981", "rules") we imagine a test, at ground zero and at #f("20", "rules") other places in the deserts of the region, fired as long before the image as the real one. The same program then predicts where the cloud should be and looks for an isolated cold patch there. Every hit is a natural cloud that would have fooled us. China fired nothing into the air in October 1979 or October 1981.

== Test 4: ozone on the next day

The heat of a nuclear fireball turns air into nitrogen oxides, about #f("0.8", "gilmore") times #f("10", "gilmore")#super[#f("32", "gilmore")] molecules per megaton #c("gilmore"), and its radiation makes ozone #c("johnston"). An ice cloud does neither. Two studies of the 1970s report less ozone over the clouds of earlier tests in satellite data #c("miller", "christie"). Nimbus 7 also carried TOMS, which mapped ozone every day. It did not see our cloud on the #f("16", "rules")th, because it scanned only to #f("51", "tomsguide") degrees #c("tomsguide"), but it passed over the region downwind on the #f("17", "rules")th.

Before opening any ozone map we computed where the debris would be by then, an area of #v("639,000", "test4_prediction/cloud_8_12_km/area_km2", digits: -3) km² centred near #v("37.5", "test4_prediction/cloud_8_12_km/centre_lat") N, #v("109.5", "test4_prediction/cloud_8_12_km/centre_lon") E, and how strong the signal should be, using measured absorption of both gases #c("atlas"). The answer was sobering: at most #v("0.9", "test4_ozone/cloud_8_12_km/largest_expected") Dobson units averaged over the area. The natural noise is #v("6.3", "test4_ozone/cloud_8_12_km/noise") units. The measured difference is #v("8.8", "test4_ozone/cloud_8_12_km/difference_17") units, or #v("1.4", "test4_ozone/cloud_8_12_km/sigma_17") times the noise. The test is neutral, as we had expected.

== Test 5: the records of the time

#todo[written from the literature search.]

== The verdict

#todo[the odds need Tests 1, 3 and 5.]

= Other explanations

Natural cirrus is the main rival. It was a day with scattered high cloud: a large natural cloud shield lies about #v("280", "observation/isolation/nearest_below_250", digits: -1) km from ours in the same image. Isolated pieces of cirrus do occur, and Test 3 counts them whatever made them, including clouds formed by wind over mountains.

A fault of the instrument can be ruled out. The cloud spans #v("8", "summary/scan_lines") scan lines and #v("23", "observation/as_filed/samples_below_285") samples, and it shows in both channels.

Low dust alone cannot explain it. Nothing near the ground is as cold as #v("225", "observation/two_channel/kelvin") K on such a day. Whatever we see was ice or debris at about #v("9.5", "test1_wind/height_from_temperature/km") km.

= What would have proved us wrong

We listed these before we looked.

- A similar cloud upwind before the test. NOAA-6 shows none, in the part it covers.
- Winds that cannot carry anything from ground zero to the cloud at any height. They can.
- Nature making such patches in such places in #f("10", "rules") % or more of the imagined tests. #todo[Test 3.]
- Records that put all debris far above the cloud. #todo[Test 5.]

= Limitations

- It is one image. The pass before it, which reached the area about #f("20", "rules") minutes after the explosion, is lost in a gap in the data from #v("04:08", "summary/gap_start") to #v("04:54", "summary/gap_end") UTC.
- The view is very slanted, so the shape of the cloud is blurred and its place depends on its height.
- The height is a puzzle. Published descriptions of nuclear clouds would put the top of a cloud from several hundred kilotons well above #f("10", "rules") km. We see nothing where winds from #f("12", "rules") to #f("16", "rules") km would have carried debris. If this is the cloud of the test, we probably see its lower part, or the ice that formed around it, and not its top.
- The chance that such a cloud can still be seen after two hours is our assumption. No measurement backs it.
- The search was not blind. We looked at images of four Chinese tests, and this is the only one that showed a clear candidate. If the odds are divided by four for this, the probability changes as given in results/verdict.json.
- The test site, the time and the size of the explosion come from the reports of others.

= How AI was used

This work was done almost entirely by an AI system. Claude, a model made by Anthropic, found the cloud while searching old satellite images for traces of Chinese tests. Other sessions of Claude checked that finding, wrote the programs, chose the rules, ran the tests and wrote this text. One session analysed the image again from the raw file without being told what had been found, and another was told to look for mistakes in the finished repository. Their reports and our answers are in REVIEW.md. The author set the question, the conditions and the order of work, and decided what to publish. No outside expert has reviewed any of this.

= Data and code

Everything is at #link(meta.repo). One command, rebuild.sh, computes every number and figure and builds this paper from the files in the repository, and compares every number in the text with the computed results. The code is under the MIT licence and the text under CC BY 4.0. The satellite data come from NASA GES DISC, NOAA NCEI and CEDA. This work contains modified Copernicus Climate Change Service information, #f("2026", "rules"). Neither the European Commission nor ECMWF is responsible for any use that may be made of the Copernicus information or data it contains.

// REFERENCES
#heading(numbering: none)[References]
#set text(9pt)
#set par(justify: false, spacing: 0.6em)
#for (i, r) in REFS.enumerate() [
  #block(above: 0.55em)[#grid(columns: (1.8em, 1fr), [#(i + 1).], [#r.text #link(r.url)])#label("ref" + str(i + 1))]
]
