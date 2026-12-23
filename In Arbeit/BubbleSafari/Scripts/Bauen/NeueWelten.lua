-- Bubble Safari: Welten 7-12 (Vulkan, Gruselwald, Gewitterberge, Tiefsee-Graben, Verwuestete Ruinen, Void), z 6620..12620, nur Landschaft. Edit-Modus, nach Map.lua + WeltenSeiten.lua.
-- Bilder: Texturen/neue_welten_boden.py / neue_welten_seiten.py, Modelle: Blender/_Skripte/voxel_neue_welten.py. Erzeugt Map.NeueWelten; darf mehrfach laufen. Ein-/Ausbauen: NeueWeltenWechsel.lua
-- Offen sind 7-9 (Vulkan, Gruselwald, Gewitterberge), siehe Daten.TAL_ENDE; 10-12 folgen, wenn die Tiere fertig sind.
local BODEN = string.split("127833172060044,133862426758249,106719213217691,99448982830525,110118135999540,87329424180236,124083657405919,129674514243640,121624792503864,107741671066831,83393617203794,117808038233524,137126070711606,116582359408870,78372125920398,120701432658069,85481417333957,73530968479602,84746582945233,90068434322185,93129052430588,107542921814734,113219308492612,108594618556011,118766548958459,98364050566413,96131985621093,108285484189398,107112638098353,91206245944190", ",") -- je 200 lang
local L, R = string.split("88932223506070,106013165009740,80918943616316,85564398043359,107677657337326,91027851997738,73934581204485,99119909123672,86309500722657,82067385565538,100032269377251,112140227318495,104763070441709,107812939013803,107166978923348,106601629451895,137171571301815,126365170108495,134179001864515,91262759543837,119958817731270,120797742931062,112581043928736,122148475664811,101434488831888,108952191104290,93656474196823,125276467876223,100870782351423,114012833542636", ","), string.split("89669702483583,88730256547756,120732836495146,112139313322563,106037328588177,105924902312720,127251559036307,76231305328874,112664987496117,115994302011154,71226165326926,90264025920436,119906930634923,76760736115034,79479590820488,94302781636368,136205692228107,102248466269053,107761501970605,107953004340630,75766624821325,104322565508051,75666471771067,81253648143494,98898804410755,96673672795457,70813357162176,77584807515956,78789788594478,102550983625424", ",")
local ENDE = "87886971589404"
local NASS = string.split("0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,70,fc,fc,7c,78,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1c0000,1e0000,3e0000,7f0000,3e0000,e0000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,70,f8,f8,f8,f0,f8,f8,f8,f8,f8,f8,f8,1fc,1fc,1fc,3fc,3fc,7dc,7dc,fdc,f9c,1f9c,1f1c,1e3c,3e3c,7e3c,7c38,79f8,7bf8,f3f8,f3fc,f3fc,e3fc,643f8,641e0,601e0,e01e0,e01c0,f01c0,1f01c0,1f01c0,1e03c0,1e03c0,3e03c0,3e01c0,3e03c0,3c03c0,3c01c0,3c01c0,7c01c0,3c01c0,3c01c0,3e01e0,3e01e0,3e00e0,3e00e0,3e00f0,1f0070,1f0070,1f0078,f8078,f8078,1f8038,7fc038,ffc03c,7fe03c,7fe03c,7ff01c,7ff01c,7ff81c,1cf81c,7c1c,7c1c,3c1c,3c3c,1c3c,1cbc,9b8,9b8,1f8,1f8,3f0,3f0,1f0,1f0,1f0,1f0,1f0,1f8,1f8,1f8,1f8,1f8,3f8,3f0,3f0,3f0,1f0,20,20,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,f80,fc0,1c0,800c0,0,0,0,0,0,0,0,0,0,0,0,1800000,1800800,1c01e00,c01e00,401e00,c00,0,0,1,0,7e0,ff8,ff8,1e0,1c0,1c0,80,6000,f000,1fc00,1fc00,1f818,1f03c,e03c,e03c,f000,100f800,1c0f800,1e0fc00,e07e00,e07f00,e07f00,470000,78000,38000,0,0,3800,3c00,1c00,c00,0,0,0,0,1c,c,0,0,0,0,0,0,c0000,c0000,c0000,0,0,0,0,0,800,1e00,401e00,e01c00,400c00,c00,1c00,1c00,1800,0,1f,1f,f,0,c000,c000,180,1c0,1e0,1c0,0,0,0,0,c00c0,c00f8,1f8,0,0,0,0,0,0,81c0,c1c0,c1e0,e1ff,1e0ff,1c0e3,0,0,1,0,0,0,18,403c,e03e,c01f,801f,1e,18,18d8,18c0,0,e0000,e0001,c0000,0,0,0,800,3800,7800,fc00,f800,f000,f000,6000,0,0,8,0,700,780,780,300,800,3c00,3c00,0,c0303,e0387,c0307,1c,1c,18,0,0,0,0,0,0,400800,400800,0,e0000,e0180,0,0,0,0,0,180,7c0,7c0,7e0,7fc,ffe,ffe,7fe,1e,1e,c,e0000,1fc000,1fe000,fe000,1ec00,8c18,c1c,43c,3e,1f,e,0,c00000,1f00000,1f00000,1e00000,101c000,101c000,8000,0,18,1c,18,0,0,0,0,0,c0,1c0,1c0,1c1,fc1,f80,7c0,7e0,1e0,c0,1e00000,1e00000,1e00000,e00080,1c0,1c0,21c0,7980,7f80,7f00,1e00,0,0,0,0,0,1800,1801,3e0000,0,0,0,0,0,0,c0,c0,0,300000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,100000,380000,300000,0,7e000,7c000,0,200000,200008,0,0,0,0,0,300000,700000,200000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,c0,c0,c0,0,0,0,0,0,300000,300000,300000,0,1,0,0,0,0,0,1e000,3f000,0,0,0,0,0,0,30000,20000,0,0,0,0,0,1,60000,60000,0,0,0,0,0,0,0,0,0,0,0,1f0000,e0000,0,0,40,c0,c0,c0,c0,0,20000,20000,0,0,0,0,0,2000,6000,0,0,0,0,0,30000,30000,0,400,e00,c00,10f8000,18ff000,187f000,1860000,1020400,1000e00,e00,400,0,0,0,0,0,0,0,20000f,20001f,7,0,30000,0,0,e00001,e00001,0,0,0,0,0,0,0,0,0,20000,0,8,60000c,600000,0,0,0,0,0,0,0,0,0,0,0,0,400,400,0,0,0,0,0,0,200000,0,0,0,0,0,0,0,0,8,c,8,0,0,0,0,0,0,0,0,0,60000,60000,0,0,0,1000000,1000000,1000018,18,8,0,0,8,8,8,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10000,30000,10000,0,0,20000,70000,70000,f0000,e0000,e0000,e0000,e0000,e0000,e0000,1e0000,e0000,f0000,f0000,f0000,f0000,f0000,f0000,78000,78000,78000,78000,38000,3c000,3c000,3e000,1e000,1f000,f000,f000,f000,7800,7800,7c00,3c00,3c00,1e00,1e00,1e00,f00,f00,f80,780,780,7c0,3c0,3c0,3c0,3e0,1e0,1e0,1e0,1e0,1e0,e0,f0,f0,e0,e0,1e0,e0,1e0,1e0,1e0,1e0,1c0,3c0,3c0,3c0,7c0,780,780,780,f80,f00,f00,1f00,1e00,3e00,3c00,3c00,7800,7800,7800,f000,f000,e000,e000,c000,8000,18000,10000,10000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1800,1000,0,1804000,6000,1006000,6000,6070,7c0,7d8,c7f0,1c7c0,767c7,7f67e7,103e7f0,107e7f0,1dde7f1,1dfe7f1,1fe771,1fc770,1c7c7ff,1cfc7ff,1f04f7c,1f00f7c,1fd8fff,1fd9fff,1ff1fff,1ff1fff,1ff3f71,1fe3f71,1763fdf,1767fdf,1fc7ffc,1fc7ffc,3c7fdc,3c7fdc,d07f60,d47f60,1c7f9f,5c7f9f,3e3f80,3e3f80,17e3ff0,17f1ff0,1ff1ff4,1ff8ff4,1ff8ffc,1dfc7fc,1ffc7fe,1ffc7ff,1dfe3ff,1dfe3ff,1ffe3fe,1ffe3fe,1fff3ff,1fff3ff,177f3ff,177f3fe,1fff3df,1fff3df,7ff3f0,7ff3f0,1c7e370,1c7e370,11ff3f0,11ff3f0,1ff3f0,1ff3f0,7ff1f6,7ff1f6,7ff1f0,7ff9f0,7ff8c0,7ff8c0,10ff8fc,11ff8fc,dffcf0,dffcf0,7ffcdd,7ffcdd,1ffcf7,1ff8f7,fff8ff,1fff9ff,1fff1f9,1fff1f9,13fe3ff,13fe3ff,1ffc7fc,1ffc7fc,1ff8ffd,ff8ffd,3d1ff0,1ff0,33ff4,23ff0,63fdf,63fdf,7c3ffc,7c3ffc,7e3ff7,1fe3fff,3e3ff9,3e3ffd,f3f77,f3f77,1ff1fc1,1ff1fc1,1cf1ff0,1c71ff0,1ff1ffc,1ff9ffc,c39fc0,c39fc0,7f9ff0,7f1ff4,0,0,0,0,0,0,0,0,0,0", ",") -- Lava/Wasser, 4er-Raster
local FARBEN = string.split("483d47,433842,413741,413741,39303b,3a303b,3d333e,362d38,352d38,312934,2c2530,2f2732,2e2631,352d38,3a303b,3d333d,39303b,39303b,312934,322a35,352d37,372e39,382f3a,3e343f,413641,39303b,352c37,38303b,3a303b,39303b,362e38,332b36,382f39,352d38,413741,403640,423842,3d343e,3a303b,332b36,372c35,413239,4d383b,4f3738,523838,513737,4b3334,6e3f30,8b482d,63392d,623b33,4c3333,6d3d2e,603a31,3c2e35,704132,6f3d2c,643a2e,473539,854831,6c3f33,753f2c,593833,362a33,423034,473031,443135,5a3831,683c30,8a482d,76412f,85452c,77412e,433135,5d3830,61382e,3b2e35,8e4729,774433,5d3d39,6d4236,764536,994d2d,914c2f,9d4f2d,bc5623,6b4136,5d3831,513533,82442a,894a2c,6a4434,7a492f,6a4630,5a4432,534331,53442e,5b472e,594c2d,46452f,45422e,3d442f,3f4b2e,414d2d,3c482d,404d2c,3a472b,3a462a,3d492b,404d2c,45522d,414e2d,424f2d,424e2e,3f4b2e,373f2f,3d472e,414d2e,424f2d,414e2d,3c472e,3d482e,3b472a,3c492b,39452a,3b482b,404e2c,3d4a2b,3c492b,39452a,414e2d,3b462e,3d482e,404d2d,3f4c2d,3c482b,3f4c2c,3e4b2c,43512d,3f4c2f,3f4c30,3f4e31,415030,425230,435431,445531,435530,40502d,41522e,40512e,3a492b,37442a,37452a,39472a,303b28,344129,3a492b,39482a,3d4c2d,42542f,39482b,39482a,455831,40512e,40502e,40512d,465831,3f4f2d,3c4c2b,42542f,455831,445630,465831,455831,43552f,3a492c,39472b,3c4c2d,3f502e,3b4a2d,3a492c,3d4d2c,3a492b,3c4c2d,39482b,40502e,3f4f2d,3b4a2b,40512e,435532,415334,425436,43563c,445840,486146,48614a,48614c,475f51,475f53,486358,455c5d,445b60,435765,455967,445865,3e5060,455a65,445a63,405261,405361,445866,425563,3c4e5e,415463,405261,415362,415562,415561,465f61,466060,445963,41575f,3f5260,3d4e5e,3e5060,3d4e5e,3c4d5e,3f5260,415560,445a63,476161,476260,465e63,465c63,475f63,466060,465d64,425661,445668,3e4e62,3e4d61,404f65,445468,425167,45536c,45526d,3f4a65,404a67,3f4a67,3f4966,3d4763,38415c,414b69,363e59,343c56,38415d,424d6b,3c4662,414b69,45506e,44506f,475272,414c6a,444f6d,45516f,424d6a,444f6e,3b4460,414b69,404b68,485373,434d6c,3d4764,455170,424c6a,45506f,45506f,3f4966,3e4865,39425e,3e4865,45506f,475272,465170,465271,475271,424d6b,444f6e,414c6a,485473,445674,3f5672,39576f,395d74,385c75,365e77,326178,316278,2f6579,2e697c,2b6a7c,276c7e,267484,287685,297887,247282,257281,287785,267482,257281,257482,257281,267482,257381,277683,297885,257382,237080,216e7e,237080,216c7e,236f80,30828d,2f808d,2f818e,2e808c,237080,237181,267583,247180,247181,257383,247181,287786,2d7e8a,2a7986,287684,24707e,24707e,25707e,27707e,256e7b,24707b,236a7b,256f7a,226479,236877,216376,226575,246a75,246c73,246b74,267076,256c76,266f75,287578,20606f,1c546c,206071,1e5b6f,256d75,236774,236975,246a74,236875,226575,216475,1e5b73,1f5d74,246b76,236975,1f5e70,216272,205f74,236776,226472,256d75,236975,246b76,246976,246a76,206172,1c576c,1e5b6c,1f5d6e,246b75,256d77,205f74,226571,236772,295d6a,3b6567,48635f,50615c,687b64,6d6954,7c6e4f,856b4a,93784f,a47f4d,bb8b4f,bb8449,c58343,d08a44,ce8743,ce8842,d18a44,c67f3b,c8803d,cd8741,c7803d,cf8842,cc8640,c7803c,ce8743,cf8843,d48d46,d18a44,c57d3a,ce8742,ce8742,c67e3b,cf8842,c67f3b,ce8741,d38c46,ce8742,cd8641,c17937,c7803c,c37b38,bd7634,bd7634,b97230,c37b38,bf7837,cd8642,ce8844,cc8542,c27b3b,c67f3f,c88242,bf783c,a7622c,a35d2a,9f5b29,ac6632,a15c2b,a55f2e,a96331,b26b36,af6834,a35e2c,a86230,b36b36,ab6532,b06934,ab6532,a7612f,a25d2c,a25d2c,a6602e,b26b36,ae6733,b06935,b06935,af6935,ac6633,9e592a,9f5a2a,ae6733,9f5a29,a05b2a,a55f2e,a6602f,ad6733,b56d37,ac6632,b26a35,ac6633,b16a36,af6833,b06934,ad6732,b16a35,ab6531,a55f2d,a35d2c,a6602f,a96432,a26033,9f5f34,905634,7c4930,6f4230,694036,5e3a33,623e3b,5b3a3e,50353e,4a313b,3e2b40,382841,322545,2c2143,2c2143,2d2244,281e3c,251c39,241b38,241b38,241b38,241b38,261c3a,2f2347,2f2447,2f2447,302449,31254a,32254a,31254a,312549,2f2347,2b2142,2b2041,2e2345,312549,31254a,2b2041,302449,32264b,2f2346,2c2143,32264b,302449,2f2448,2f2348,31234b,342450,2a1e41,281c3e,2f1e4a,331f50,241b37,281d3e,332150,50287f,3b235c,6729a7,4d257c,372157,58278d,5d2897,632aa0,62299e,482573,57278c,4b2677,532885,56288a,3b205e,3d2260,4d267b,382356,412566,432669,58268e,56268c,6428a3,57288b,362453,291f3f,342351,3e2561,462270,43246a,2d2144,602a9c,6529a3,552789,6229a0,5b2992,60299c,522584,392359,642aa2,562889,5d2a95,44286b,4f287d,4a2476,522784,44246c,45276d,46276e,342152,30204a,46276e,482573,492575|413741,3d333e,3c323c,3d333e,3f3540,413741,3f353f,3f353f,3b313c,3c333d,3b323c,352d38,302833,322a35,342c37,352d38,332b36,362e39,3b323c,433843,473b46,3b323d,3e343f,3c323d,3f3540,3e343e,382f3a,392f3a,332b36,39303b,3a313c,413741,413641,403641,413641,413741,443944,3e343f,3d343e,372e39,3b2e36,3f2f34,372c35,2f2833,312934,4f3636,77412f,88482e,6c3f32,643e36,693b2d,543632,9f4d28,8b482b,5d3a35,723f2d,5f3a32,85462d,5b3831,503636,453236,413137,7d432d,453135,362d36,7e442e,b85524,884931,844831,704032,633c32,6f3d2c,503535,78402b,7c422c,9b4c29,7e442e,7b432e,6d3f31,994c29,7f452f,78412e,6e3e2e,653c31,5b3932,84462e,5c3a34,984c2a,5f3b33,743f2c,613b2f,403031,3e3333,5f422f,554131,61452d,634c2d,51452e,5f502c,504b2d,41442c,3d452c,38422b,3d492c,404d2c,3d4a2b,3c472c,3d4a2b,404d2c,36402c,3a442e,3d472e,39432f,3c472e,3d492e,3c482d,414d2e,3d482e,39422f,39432f,363e2f,3b462e,3c482c,39432d,363e2f,404c2d,3e4b2c,404d2c,3f4b2e,43502d,3e4b2c,3e4a2d,39442d,43502d,404c2d,3e492e,404c2e,3e4a2e,3d4a2c,3f4c2c,3d4a2c,3b492c,3a482c,3f4d2e,3d4b2c,3c4a2d,40502d,42532f,3c4c2c,3f4f2e,39482b,3c4c2d,3c4c2e,3b4a2d,3e4f2e,42542f,40512e,42532f,475a32,455831,475a32,455730,40502d,3a492b,39472b,38472b,38472b,3b4a2c,3b4a2c,3a492c,364329,303b28,37452a,313c28,37452a,40512d,3e4e2d,3e4f2d,39472a,3d4d2c,40512e,3e4f2d,39482c,344029,3a492b,364329,3b4b2b,40512e,42532f,3d4d2d,3f5032,3a4832,3a4a37,374538,3d4e3e,3d4e42,354441,3f534a,445b53,475f59,465f5b,476260,41585b,40555f,41595c,41585d,415561,465e62,455c64,445b61,435961,415462,415660,415461,455c61,465c65,435961,445965,415563,3b4b5c,405362,405262,3e5060,455a64,455d62,465d65,465d63,476161,476161,445864,425564,455966,425563,3c4d5d,3b4b5d,405360,415463,3b4c5d,3f5161,415263,425366,435367,3f4d64,3d4b63,3c4961,3e4a64,43506b,3e4965,465271,444f6e,3d4765,3e4865,3f4a68,475373,444f6d,3f4966,353e58,353e58,414c6a,434e6d,414b6a,424c6b,3f4967,3f4967,444f6f,455170,424d6b,3a435f,434e6c,444f6e,404b68,3b4460,3c4663,39425e,404a68,404b68,3f4a67,39425e,3c4562,3d4764,3c4562,455170,404a68,424c6b,465170,404a68,434e6d,424c6a,3d4663,3f4966,475373,3e506d,3c526e,3a5670,375a71,366377,336278,306278,2f6a7d,2b667b,296b7d,2b7685,2d7e8b,2a7a88,237081,237080,297987,388d98,2c7d8b,2b7b89,2b7c8a,297987,287786,267483,267482,287785,247181,237080,247282,226f7f,216d7e,2b7b89,328591,226f7f,287685,247182,31838f,267483,2c7d89,257281,257382,2e808d,2a7988,216d7e,247281,267482,226e7e,24717f,257281,24707e,26707f,236f7b,246f7b,246a78,256e78,226673,226675,216273,236874,246976,246a75,216272,236872,1d576d,216470,246a74,226571,246c74,1d576a,1e5c6c,256d74,1d576d,277277,216475,246b76,216273,1f5d6e,226571,216371,277378,226771,226470,1d596a,1c5669,277376,226673,236873,246a75,205f6e,1e5b6b,20616e,246a74,216273,236775,236976,256d77,226575,246a76,256d77,267077,2e7275,386166,466863,597464,657965,707158,88815b,857958,927b52,9e774a,b3864e,bd8041,c5803d,c07836,bf7736,d28b45,cc8640,c7803b,c7803c,c7803c,d18a44,cf8843,c7803d,d28b45,d28b45,cf8843,ce8843,d28c45,d28c45,cb853f,c57e3a,c37c38,d28c46,d08a44,d38d46,d28c46,c27a37,be7634,c47d39,d58e47,ce8742,cb8440,c8813e,ce8742,cc8441,ce8843,ce8843,c8813e,c57d3d,c27b3b,be783a,bd7639,b46d33,ab652f,a8632d,a7622d,a8632f,a35e2c,a25d2c,a7612f,b06934,b26a35,ad6732,b26b36,ab6431,ae6733,b06934,ab6531,a86230,a6602f,b56d38,b26a36,b16a35,ad6632,ac6531,a9632f,b26b36,b36c37,a6602e,af6834,a5602e,ad6733,ae6733,b36c37,b36b36,a86230,a6602e,a96330,a6602e,a7612e,a25d2c,b26b36,af6833,b46d37,b06934,af6833,ad6732,b26a35,b36c36,b56e38,ab693b,8b512f,875135,8b563d,6f4334,764a3f,66403d,654141,563840,462f3e,46314a,372845,2d2143,281e3d,271d3b,261c3a,291f3f,2c2143,2b2042,2f2447,2d2244,31254a,2e2346,2d2243,261d3a,271d3c,271d3b,291f3e,2b2041,291e3e,251c39,2a1f40,2d2245,31254a,302448,2e2346,32264b,2c2143,2e2345,31254a,2b2041,302448,2e2346,2c2143,2a2040,2d2245,2c2142,291d3f,3a2659,362353,392557,44266b,46276f,43256a,3b225d,3a1f5d,391e5c,342151,622a9e,3b245b,271d3d,3e2262,3c2061,251b38,692aab,61289e,3c245e,46266f,2f2147,2f2247,3f2064,2c1f43,2c1e45,251c39,2f1d4a,2f2247,502880,4c2778,462270,3d2261,492773,4f277e,412666,402565,402565,44266a,291f3f,32234c,4b2778,462470,552789,4f267f,4d277a,43256a,512881,4b2777,502880,532585,5e2799,502580,5c2994,32224d,3c245e,4f257f,57268c,4f257f,502681,492674,57298b,632aa0|3e343f,3d333e,39303b,3a313b,3f353f,39303b,3b323d,3a313c,342c37,3a313c,39303b,3f3540,473b45,453a44,443944,443944,433842,473b46,3d333e,3a313b,3a303b,39303b,352c37,3e343e,3e343f,342c37,332a35,342c36,312934,352d38,332b36,39303a,413741,3f3540,3f353f,3e343f,3e343e,413641,362e39,2e2732,322934,4e383b,4f3a3e,4a3c45,5d3f3d,543938,352c36,4b3231,4c3333,4c3537,6a3d30,79422e,6b4035,88482e,4d3434,62392d,613a31,613930,724030,61403c,89482e,77422f,8b492e,533837,6e3c2b,5a3a36,523430,743e29,5f382d,432f31,8a482d,643c32,3c3039,5f3930,3f343e,6c4136,78412e,553836,7d432e,82442b,733f2d,553530,583630,81442c,8f482a,9f4e29,5b3b36,884930,92492a,653e33,523833,69422f,65432f,74482b,4a3e35,5b4730,4b4132,5e472c,3f3c31,403f30,3c3e2f,353c2f,3e492d,3b472c,3b472c,404e2c,3f4b2e,3c482c,3e4a2d,3b452d,363f2f,37402f,333a30,3d472e,363e2f,3c462e,3e4a2e,37402d,3c472d,43502d,36402c,3a452c,3c492b,404c2d,39432e,37412d,38422e,373f2f,404c2d,404d2c,3b462d,3c472e,3e4b2c,3e4a2d,414d2e,3d492c,39452c,3d492c,3e4b2d,3c482e,3c492b,404f2d,3b482b,3e4d2c,3c4a2d,41512e,465932,455730,43552f,40512d,3e4f2c,3d4c2b,39482b,3f4f2d,3f502d,43542f,40502d,3f502d,41522e,3b4a2b,39472a,3e4e2d,354229,37442a,3d4d2b,3c4c2b,36442a,3b4a2c,38462a,3e4e2d,41522e,455730,475a32,43552f,42532e,3d4d2c,435530,3e4e2d,36442a,313c28,333f29,333f29,3f4f2d,42532f,475a32,3c4c2b,39472a,323e28,323f28,36432a,415432,425639,41543b,42563f,435744,3d5043,3f5447,445a4f,455a55,415455,465e5c,445960,3c4c5b,3a4b5c,405362,425562,476161,465f60,48655e,455b65,405361,405360,445964,3e4f5f,425663,455a66,445864,455c61,476161,486262,476161,47625f,465f61,476260,475f64,49685c,47635f,476161,486261,49675d,476062,486261,465d64,455b63,435764,3c4d5e,415363,435665,445568,445767,425166,47576d,47576e,3f4e63,3e4b62,3d4961,44516d,3b4561,3c4663,3d4764,424c6a,3a4460,3d4764,3e4866,3f4967,3a435e,3c4662,465170,3e4865,3d4764,3f4a67,3c4562,424d6b,465271,424d6b,404b68,3b4460,39425e,39425e,3f4a68,414c6b,414b6a,434e6d,414b6a,465171,45506f,414b69,44506e,3b4460,3c4662,39425d,414b69,3b4460,414b69,444f6e,39435e,404a67,373f5a,39435e,3e4e69,435775,425775,3d5974,3a5973,385d77,376479,36677b,346c7e,2b6479,2a667b,296b7d,307f8c,297887,368a95,287786,287886,2c7c8a,206c7d,226f7f,226f7f,237080,257382,267482,277583,2e7f8c,31848f,2d7e8b,257282,2e7f8c,31848f,2a7a88,237080,257382,2a7988,247281,267483,237080,287683,287784,257381,267483,297987,267482,237081,277684,277684,2b7987,2a7785,287482,2a7282,2a6f80,256b7b,236677,236676,256e78,256e78,256f76,206270,1e5c6e,256d76,256e76,256d77,216375,206174,1f5c73,1f5e74,206074,226575,256d77,256d76,246b76,216474,226573,226675,246b76,246c73,246b76,1e596f,216272,277478,236874,236875,226673,226475,256d74,236871,1f5c6c,216370,236874,236872,287578,206170,256e75,205f6d,1d586a,216471,21626f,1d596d,225e6c,2b636b,357070,396c6e,4b756c,4f6c65,637362,6f6e57,837e5b,887f5a,877454,917650,a27b4d,b8844a,c98746,cb8440,c67f3c,cb8440,c9813e,d38c46,d18a45,cb8440,d08944,d08a44,c8813c,c8813d,c7803c,c57d3a,cd8640,ce8742,cd8641,c8813d,c27a38,cd8642,cf8944,cd8642,cc8541,cb8440,c9813e,ce8742,ca833e,d08943,bc7432,bc7432,c17a37,d08a44,d58f47,c27b39,c9823f,ca8340,c7803f,c27b3b,be7739,be773a,b56e34,b87137,b66f36,b77038,b46d36,b26b35,a8622f,b36b37,ab6431,a45e2d,ae6733,aa6431,ac6532,a7612f,a35e2c,ab6532,aa6431,a35d2c,ad6733,a86230,a7612f,aa6430,a6602e,a45e2d,a96330,a8622f,a7612f,a6602e,a25d2c,a35e2d,a25d2c,ac6632,b46c37,ae6833,a7612f,b46d37,b06935,af6833,b26b36,b56d38,a7612e,ab6530,a5602e,ab6531,b36b36,ae6733,ae6732,ad6733,98592f,8a5130,874e2d,834f36,7e4e3d,774b3e,6c443c,64403e,5e3d40,543844,4a3140,3f2b3c,372743,2f2347,2f2447,2e2346,2c2142,2a1f3f,2d2245,2d2244,251c39,2b2041,302448,2c2143,2c2143,2f2347,2c2142,291f3e,291f3f,2a1f3f,2a2040,271d3b,2f2347,32264b,2e2245,271e3c,2a2040,261c3a,251c39,2c2142,2c2143,2e2245,2e2346,302448,32264b,33264c,2b1f42,31234a,2a1e40,291c3f,2c1e45,392558,482772,472670,362254,4c2778,422469,4e267e,58298d,5f299a,532785,482573,5b2992,5c2994,532685,342152,251b39,3c1f61,512682,3e2462,382258,422568,45266d,492376,342051,3d2560,5b2893,412067,3b205d,6229a0,5b2794,57278c,552888,60289c,4a2676,492176,482373,3b265c,342151,472770,542786,3b225c,472173,492575,3a235a,43216c,482373,422667,33224f,4a2776,482672,492574,62299f,482673,612a9d,422568,542886,532784,6829aa,58278f", "|")
for k = 1, 3 do FARBEN[k] = string.split(FARBEN[k], ",") end
local VER = if workspace.Map:GetAttribute("Laengen") == "kurz" then 1200 else 0
local Z0, W0 = 6620 - VER, 6660 - VER -- Boden bzw. Waende beginnen hier
local V, CF, rgb = Vector3.new, CFrame.new, Color3.fromRGB
local SS, Map = game:GetService("ServerStorage"), workspace.Map
local rng = Random.new(712)
local WELTEN = {
	{ id = "vulkan", name = "VULKAN", modell = 134063815180834, glut = rgb(255, 106, 20), oben = rgb(58, 48, 58), wand = rgb(42, 35, 44), schrift = rgb(255, 200, 90),
		boden = { "Lavakristall", "Basalt", "Lavakristall", "Kohlebaum", "Schlot" }, stufe = { "Kohlebaum", "Lavakristall", "Basalt", "Schlot" },
		gross = { { "Schaedel", 60, 30, 180, 1.5 }, { "Schaedel", -61, 30, 640, 1.4 }, { "Vulkan", 200, 83, 660, V(5.5, 8.5, 5.5) }, { "Vulkan", -188, 83, 330, V(4.8, 7, 4.8) }, { "Vulkan", -176, 83, 900, V(4, 5.5, 4) } } },
	{ id = "grusel", name = "GRUSELWALD", modell = 96516697049502, glut = rgb(110, 240, 60), oben = rgb(62, 78, 46), wand = rgb(50, 43, 62), schrift = rgb(170, 255, 120),
		boden = { "Grabstein", "Kuerbis", "Leuchtpilz", "Kreuz", "Zaun", "Laterne", "Grabstein" }, stufe = { "Spukbaum", "Kuerbis", "Leuchtpilz", "Spukbaum", "Laterne", "Grabstein" },
		gross = { { "Spukhaus", -136, 84, 330, 5 }, { "Gesichtsbaum", 130, 84, 420, 4.4 }, { "Gesichtsbaum", -132, 84, 720, 4 }, { "Spukhaus", 130, 84, 830, 4.6 } } },
	{ id = "gewitter", name = "GEWITTERBERGE", modell = 114257134169050, glut = rgb(255, 214, 60), oben = rgb(74, 92, 112), wand = rgb(58, 70, 104), schrift = rgb(255, 235, 120),
		boden = { "Blitzkristall", "Runensaeule", "Blitzkristall", "Banner" }, stufe = { "Blitzkristall", "Banner", "Runensaeule" },
		gross = { { "Sturmturm", 154, 83, 620, 5 }, { "Sturmturm", -142, 83, 300, 3.6 }, { "Insel", -62, 118, 220, 2.4 }, { "Insel", 66, 126, 420, 2.8 }, { "Insel", -70, 124, 700, 3 }, { "Blitz", 118, 84, 250, 3 }, { "Blitz", -122, 84, 520, 3.4 }, { "Blitz", 124, 84, 860, 3 } } },
	{ id = "tiefsee", name = "TIEFSEE-GRABEN", modell = 76826617496755, glut = rgb(60, 235, 250), oben = rgb(36, 110, 124), wand = rgb(24, 60, 100), schrift = rgb(150, 250, 255),
		boden = { "KoralleP", "Seetang", "KoralleC", "Muschel", "KoralleV", "Truhe", "Seetang" }, stufe = { "Seetang", "KoralleP", "KoralleC", "Seetang", "KoralleV" },
		gross = { { "Wrack", 152, 84, 300, 4 }, { "Leuchtturm", -124, 84, 200, 3.4 }, { "Walskelett", -164, 84, 620, 4 }, { "Wrack", 148, 84, 820, 3.6 }, { "Qualle", 44, 60, 150, 1.8 }, { "Qualle", -45, 66, 390, 2 }, { "Qualle", 46, 58, 560, 1.7 }, { "Qualle", -44, 62, 780, 1.9 }, { "Qualle", 42, 72, 900, 2.1 } } },
	{ id = "ruinen", name = "VERWÜSTETE RUINEN", modell = 118091173455725, glut = rgb(255, 170, 40), oben = rgb(196, 124, 62), wand = rgb(150, 86, 42), schrift = rgb(255, 225, 130),
		boden = { "SaeuleBruch", "Feuerschale", "Saeule", "Obelisk", "Feuerschale" }, stufe = { "Saeule", "Feuerschale", "SaeuleBruch", "Obelisk" },
		gross = { { "Titan", 138, 82, 560, 4.6 }, { "Titan", -138, 82, 850, 4.2 }, { "Tempelinsel", -66, 120, 300, 2.8 }, { "Tempelinsel", 70, 126, 780, 3 }, { "Steinkopf", -59, 30, 440, 1.25 }, { "Steinkopf", 59, 30, 160, 1.25 }, { "Steinkopf", 132, 84, 240, 4.4 } } },
	{ id = "void", name = "VOID", modell = 96666200375229, glut = rgb(176, 70, 255), oben = rgb(48, 38, 72), wand = rgb(38, 30, 60), schrift = rgb(225, 170, 255),
		boden = { "Voidkristall", "Altar", "Voidkristall", "Wuerfel" }, stufe = { "Voidkristall", "Wuerfel", "Altar", "Voidkristall" },
		gross = { { "Portal", 136, 84, 330, 4.4 }, { "Planet", -120, 190, 560, 4 }, { "Portal", -126, 84, 860, 3.8 }, { "Insel", 64, 122, 190, 2.6 }, { "Insel", -66, 118, 260, 2.8 }, { "Wuerfel", -46, 88, 120, 2.6 }, { "Wuerfel", 48, 96, 450, 3 }, { "Wuerfel", -44, 92, 700, 3 }, { "Wuerfel", 46, 86, 800, 2.6 } } },
}
-- Groesse der kleinen Deko (Massstab) und wie nah sie an die Mitte darf
local MASS = { Lavakristall = 1.7, Basalt = 1.3, Kohlebaum = 2, Schlot = 1.5, Grabstein = 1.5, Kuerbis = 1.5, Leuchtpilz = 1.6, Kreuz = 1.5, Zaun = 1.4, Laterne = 1.6, Spukbaum = 1.7, Blitzkristall = 1.6, Runensaeule = 1.2, Banner = 1.1,
	KoralleP = 1.5, KoralleC = 1.5, KoralleV = 1.5, Seetang = 1.5, Muschel = 1.3, Truhe = 1.3, SaeuleBruch = 1.4, Feuerschale = 1.5, Saeule = 1.2, Obelisk = 1.2, Voidkristall = 1.6, Altar = 1.2, Wuerfel = 1.5 }

-- ===== Vorlagen: ServerStorage.BS_Welten/<welt>/<Name> (Teile relativ zum Ursprung) =====
local vorlagen = SS:FindFirstChild("BS_Welten") or Instance.new("Folder")
vorlagen.Name, vorlagen.Parent = "BS_Welten", SS
for _, w in WELTEN do
	local alt = vorlagen:FindFirstChild(w.id)
	if alt and alt:GetAttribute("Asset") ~= w.modell then alt:Destroy() alt = nil end
	if not alt then
		local m = game:GetService("InsertService"):LoadAsset(w.modell)
		local f = Instance.new("Folder")
		f.Name = w.id
		f:SetAttribute("Asset", w.modell)
		for _, p in m:GetDescendants() do
			if p:IsA("MeshPart") then
				local n = string.split(p.Name, "_")
				local o = f:FindFirstChild(n[2]) or Instance.new("Folder")
				o.Name, o.Parent = n[2], f
				local glut = n[3] == "G"
				p.Name = if glut then "Glut" else "Teil"
				p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, not glut
				p.Material = if glut then Enum.Material.Neon else Enum.Material.Plastic
				p.Color = if glut then w.glut else rgb(255, 255, 255)
				if glut then p.TextureID = "" end
				p.Parent = o
			end
		end
		m:Destroy()
		f.Parent = vorlagen
	end
	task.wait()
end

local alt = Map:FindFirstChild("NeueWelten")
if alt then alt:Destroy() end
local ganz = Instance.new("Folder")
ganz.Name = "NeueWelten"
local function setze(ziel, w, name, cf, s) -- s: Zahl oder Vector3 (Breite, Hoehe, Tiefe)
	if typeof(s) == "number" then s = V(s, s, s) end
	local v = assert(vorlagen[w.id]:FindFirstChild(name), name)
	local m = Instance.new("Model")
	m.Name = name
	for _, p in v:GetChildren() do
		local c = p:Clone()
		c.Size = p.Size * (p.CFrame.Rotation:Inverse() * s):Abs()
		c.CFrame = cf * CF(p.Position * s) * p.CFrame.Rotation
		c.Parent = m
	end
	m.Parent = ziel
	return m
end
local function teil(ziel, name, size, cf, farbe)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanTouch, p.TopSurface, p.BottomSurface = name, true, false, Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Size, p.CFrame, p.Color, p.Material = size, cf, farbe, Enum.Material.SmoothPlastic
	p.Parent = ziel
	return p
end
local function bild(p, face, id, u, v)
	local t = Instance.new("Texture")
	t.Name, t.Face, t.Texture, t.StudsPerTileU, t.StudsPerTileV, t.OffsetStudsU, t.OffsetStudsV = "SeitenBild", face, "rbxassetid://" .. id, 204, 168, u, v
	t.Parent = p
end
local function decal(p, face, id)
	local d = Instance.new("Decal")
	d.Name, d.Face, d.Texture, d.Parent = "Bild", face, "rbxassetid://" .. id, p
end
-- ===== Boden, Waende, Hochebene, Schlucht-Ende =====
local gel = Instance.new("Folder")
gel.Name, gel.Parent = "Gelaende", ganz
for i = 0, 29 do
	local w = WELTEN[i // 5 + 1]
	decal(teil(gel, "Boden", V(100, 1, 200), CF(0, -0.5, Z0 + i * 200 + 100) * CFrame.Angles(0, math.pi, 0), w.wand), Enum.NormalId.Top, BODEN[i + 1])
	for _, s in { -1, 1 } do
		local id = (if s < 0 then L else R)[i + 1]
		for k = 0, 2 do
			local h, m = 27 * (k + 1), W0 + i * 200 + 100
			local farbe, dreh = Color3.fromHex(FARBEN[k + 1][i * 20 + 11]), CFrame.Angles(0, s * math.pi / 2, 0)
			bild(teil(gel, "Wand", V(200, h, 16), CF(s * (58 + 16 * k), h / 2, m) * dreh, farbe), Enum.NormalId.Front, id, 2, ({ 139, 83, 27 })[k + 1])
			local d = teil(gel, "Decke", V(200, 3, 18), CF(s * (57 + 16 * k), h + 1.5, m) * dreh, farbe)
			bild(d, Enum.NormalId.Top, id, 2, ({ 114, 58, 2 })[k + 1])
			bild(d, Enum.NormalId.Front, id, 2, ({ 114, 58, 2 })[k + 1] + 18)
		end
	end
end
for i, w in WELTEN do
	for _, s in { -1, 1 } do teil(gel, "Hochebene", V(210, 84, 1000), CF(s * 203, 42, W0 + (i - 0.5) * 1000), w.oben) end
end
local V6 = WELTEN[6]
teil(gel, "Hochebene", V(100, 84, 40), CF(0, 42, 12640 - VER), V6.oben)
decal(teil(gel, "Schluchtende", V(100, 81, 1), CF(0, 40.5, 12619.5 - VER), V6.wand), Enum.NormalId.Front, ENDE)
task.wait()

-- ===== je Welt: Torbogen, Deko =====
local function istNass(x, z)
	for dz = -4, 4, 4 do
		local zeile = tonumber(NASS[(z + dz - Z0) // 4 + 1] or "0", 16)
		for dx = -4, 4, 4 do if bit32.btest(zeile, bit32.lshift(1, math.clamp((x + dx + 50) // 4, 0, 24))) then return true end end
	end
	return false
end
for i, w in WELTEN do
	local f, von = Instance.new("Folder"), Z0 + (i - 1) * 1000
	f.Name = w.id
	for _, sx in { -1, 1 } do setze(f, w, "Pfeiler", CF(sx * 58, 27, von) * CFrame.Angles(0, if sx > 0 then 0.0 else math.pi * 2, 0), 2.4) end
	setze(f, w, "Balken", CF(0, 84, von), 2.4)
	setze(f, w, "Schild", CF(0, 84, von - 6), 2.4)
	local t = Map.Tal.Kristall.BiomName:Clone()
	t.CFrame = CFrame.lookAt(V(0, 91.2, von - 8.9), V(0, 91.2, von - 20))
	local tl = t:FindFirstChildWhichIsA("TextLabel", true)
	tl.Text, tl.TextColor3 = w.name, w.schrift
	t.Parent = f
	local nr = 0
	for _, s in { -1, 1 } do
		-- Boden: am Wandfuss, Mitte bleibt frei
		for z = von + 34, von + 970, 23 do
			local x, zz = s * rng:NextNumber(28, 43), z + rng:NextNumber(-6, 6)
			nr += 1
			local name = w.boden[nr % #w.boden + 1]
			if not istNass(x, zz) then
				local y = if name == "Wuerfel" then rng:NextNumber(4, 9) else 0
				setze(f, w, name, CF(x, y, zz) * CFrame.Angles(0, if name == "Zaun" then math.pi / 2 else rng:NextNumber(-0.6, 0.6) + (if s > 0 then -0.4 else 0.4), 0), (MASS[name] or 1.5) * rng:NextNumber(0.85, 1.15))
			end
		end
		-- Stufen: vorderer Teil bleibt frei, damit nichts ueber der Schlucht haengt
		for k = 1, 3 do
			for z = von + 30, von + 980, 38 do
				nr += 1
				local name = w.stufe[nr % #w.stufe + 1]
				local x, zz = s * (if k < 3 then 42 + 16 * k + rng:NextNumber(0, 2) else rng:NextNumber(97, 114)), z + rng:NextNumber(-10, 10)
				local frei = true
				for _, g in w.gross do if g[3] < 100 and math.abs(g[2] - x) < 14 + (if typeof(g[5]) == "number" then g[5] * 9 else 75) and math.abs(von + g[4] - zz) < 14 + (if typeof(g[5]) == "number" then g[5] * 12 else 75) and (k == 3) == (g[3] > 60) then frei = false end end
				if frei then
					local y = if name == "Wuerfel" then 5 else 0
					setze(f, w, name, CF(x, 27 * k + 3 + y, zz) * CFrame.Angles(0, rng:NextNumber(-0.7, 0.7) + (if s > 0 then -0.5 else 0.5), 0), (MASS[name] or 1.5) * rng:NextNumber(0.9, 1.25) * (if k == 3 then 1.5 else 1))
				end
			end
		end
	end
	for _, g in w.gross do -- Wahrzeichen schauen schraeg zur anfliegenden Blase
		local pos = V(g[2], g[3], von + g[4])
		local dreh = if g[1] == "Wrack" or g[1] == "Blitz" then CFrame.Angles(0, if g[2] > 0 then 0.5 else -0.5, 0) else CFrame.lookAt(V(), V(-math.sign(g[2]) * 1, 0, -1)).Rotation
		local m = setze(f, w, g[1], CF(pos) * dreh, g[5])
		if g[1] == "Blitz" or g[1] == "Qualle" or g[1] == "Insel" or g[1] == "Tempelinsel" or g[1] == "Planet" then m:SetAttribute("Bewegt", g[1]) game:GetService("CollectionService"):AddTag(m, "NeueWeltBewegt") end
	end
	f.Parent = ganz
	task.wait()
end
ganz.Parent = Map
-- altes Schlucht-Ende (Drachentor + Erde dahinter) ins Lager
local lager = SS:FindFirstChild("WeltenEndeAlt") or Instance.new("Folder")
lager.Name, lager.Parent = "WeltenEndeAlt", SS
for _, o in { Map, Map.Gelaende } do
	for _, p in (if o == Map then (Map:FindFirstChild("Seiten_Gemalt") or Map):GetChildren() else o:GetChildren()) do
		if p.Name == "Drachentor" or ((p.Name == "Hochebene" or p.Name == "HochGras") and p.Position.Z == 6640 - VER and p.Position.X == 0) then
			p:SetAttribute("Heim", p.Parent.Name)
			p.Parent = lager
		end
	end
end
local n, tz = 0, 0
for _, p in ganz:GetDescendants() do if p:IsA("BasePart") then n += 1 end end
return ("Neue Welten: %d Teile, altes Ende: %d Teile im Lager"):format(n, #lager:GetChildren())
