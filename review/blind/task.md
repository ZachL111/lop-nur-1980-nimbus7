> The task as the separate session received it on 24 December 2026, 07:37 UTC. Only the folder names are shortened. The tool that started the session also passed on a text that named the question (whether a cold cloud in this image is the cloud of a nuclear test). We had not intended that. The session reported it by itself, see section 0 of its [report](report.md).

You are doing an independent decode and description of one raw satellite data file. Someone else will compare your numbers with theirs, so you must work only from the raw file and official format documentation. You are deliberately not being told what anyone else found.

INPUT (read-only, do not modify):
input/Nimbus7-THIRCLDT_1980m1016t053044_o09992_DR6306.TAP
It is a NASA Nimbus 7 THIR (Temperature Humidity Infrared Radiometer) calibrated located data tape file: one orbit, two channels (11.5 micron window and 6.7 micron water vapour).

WORK FOLDER (write everything here, and only here):
work/

ISOLATION RULES, important:
- Do not open, list or search any other local folder. In particular do not look in Downloads, other scratchpad folders, git repositories, memory folders or any project folder. There may be other people's work there and seeing it would spoil the exercise.
- Web use is allowed ONLY for instrument and format documentation (for example the public "doc" folder at https://acdisc.gesdisc.eosdis.nasa.gov/data/Nimbus7_THIR_Level1/THIRN7L1CLDT.001/doc/ , the NASA NTRS "Nimbus 7 Users' Guide", the SIMH .TAP container format) and for neutral reference data (coastline, lake outlines, elevation, standard atmosphere tables). Do NOT search for events, news or papers about this date or this orbit.
- If you recognise or guess why someone might be interested in this file, say so in the report, say when, and do not let it change your method.

PRACTICAL RULES:
- Python with numpy, scipy, matplotlib, pandas, xarray, netCDF4, h5py, pyproj, shapely, pillow, pypdf, pdfplumber: python . Always run it with -I and the full path, for example: python -I work/decode.py
- Do not install packages into that environment. Keep each process below 3 GB of memory. No background jobs left running at the end.
- In shell commands call programs by full path, no variables as the command word, no zsh arrays or expansion flags, no eval.
- Write your own decoder from the documentation. Do not look for or reuse someone else's.

QUESTIONS, answer each with numbers and an uncertainty, and say how you got it:
1. Structure and decode. Container, record layout, sample counts per scan for each channel, calibration, scan timing. Show at least three independent checks that your decode is right (for example the space view level, the Earth limb, coastlines, plausible sea temperatures, housekeeping).
2. Isolated cold patches. Search the WHOLE orbit for isolated cold patches in the 11.5 micron channel over land: compact groups of samples at least 30 K colder than an otherwise clear, uniform surrounding scene. You choose and state the exact algorithm before you look at its output, then run it once, and then state any changes you made and why. Rank the results by contrast. For each of the top fifteen give: time (UTC), scan and sample number (state your numbering), latitude and longitude as given by the file, coldest brightness temperature, surrounding brightness temperature and its spread, number of samples more than 13 K below the surroundings, approximate size in km, viewing angle from vertical, and the 6.7 micron value at the same place. Say how much clear land scene (in square km) you searched.
3. Geometry. (a) Is there scan-to-scan jitter in where the Earth starts on each scan line? Measure its pattern and size. (b) How accurate are the positions in the file? Measure the offset against coastlines, lakes or terrain, over the whole orbit and separately within about 1000 km of each of your three highest ranked patches. (c) How do sample numbers in the 6.7 micron channel correspond to sample numbers in the 11.5 micron channel? Fit slope and offset over the whole orbit, and check whether they change along the orbit or across the scan.
4. Height and true position for each of your three highest ranked patches. Estimate cloud top temperature using both channels (consider that the patch may not fill each sample and may be partly transparent), convert it to a height range with a standard or reasonable atmosphere (state which), and give the parallax: where the cloud really is for heights of 6, 8, 10, 12, 14 km after your position corrections.
5. Surroundings. For each of those three patches, describe the 500 km around it in both channels, with numbers: anything a careful reader should know about the scene, including other cloud, surface patterns and data problems.
6. What could make you wrong. The two or three weakest points of your own analysis.

DELIVERABLES in the work folder:
- report.md (plain language, all numbers with units, tables for question 2)
- results.json (every number quoted in the report, machine readable)
- your scripts, runnable with one command each, and two or three PNG figures that you have actually looked at with the Read tool
Your final message must be a self-contained summary of the answers to questions 1 to 6 with the key numbers (it is read by someone who will not open your files first). Do not exaggerate; if something could not be determined, say so.
