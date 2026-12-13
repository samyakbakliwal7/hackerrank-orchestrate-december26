# Agent run

Cases 500 · wall time 37s

| Result | Cases |
|---|---|
| Accepted on the first submission | 405 (81.0%) |
| Accepted after a gate rejection (same model) | 82 |
| Escalated to the backup model (accepted there) | 13 (13) |
| Fallback to the engine row (errors) | 0 (0) |
| Mean model turns / tool calls | 4.1 / 6.3 |

| Model | Input | of which cached | Output | Thinking |
|---|---|---|---|---|
| gemini-3.5-flash-lite | 10,890,576 | 3,752,006 | 327,904 | 671,944 |
| gemini-4-hydrogen | 225,083 | 76,271 | 14,692 | 14,272 |

Agent-turn cost $6.21 · $0.0124 per case (creative descriptions are in the usage ledger)

| Case | Route | Outcome | First try | Escalated | Turns | Tools | First gate problems |
|---|---|---|---|---|---|---|---|
| case_36 | easy | accepted | True | False | 4 | 5 |  |
| case_37 | easy | accepted | True | False | 5 | 6 |  |
| case_38 | easy | accepted | True | False | 3 | 4 |  |
| case_41 | hard | accepted | True | False | 6 | 10 |  |
| case_43 | easy | accepted | True | False | 3 | 3 |  |
| case_44 | easy | accepted | True | False | 4 | 6 |  |
| case_46 | hard | accepted | True | False | 3 | 7 |  |
| case_47 | hard | accepted | False | False | 4 | 6 | the question asks for a test: add a proposed comparison |
| case_48 | hard | accepted | True | False | 4 | 8 |  |
| case_49 | easy | accepted | True | False | 3 | 3 |  |
| case_50 | hard | accepted | True | False | 4 | 7 |  |
| case_52 | hard | accepted | True | False | 3 | 9 |  |
| case_54 | easy | accepted | True | False | 4 | 7 |  |
| case_55 | hard | accepted | True | False | 4 | 6 |  |
| case_57 | hard | accepted | True | False | 6 | 9 |  |
| case_58 | hard | accepted | False | False | 6 | 7 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_131); you targeted ad_184; the question asks for a test: add a |
| case_59 | easy | accepted | True | False | 2 | 3 |  |
| case_60 | easy | accepted | True | False | 8 | 9 |  |
| case_61 | hard | accepted | False | False | 6 | 8 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_63); you targeted ad_64 |
| case_62 | easy | accepted | True | False | 4 | 4 |  |
| case_63 | easy | accepted | True | False | 2 | 3 |  |
| case_64 | hard | accepted | True | False | 5 | 11 |  |
| case_65 | easy | accepted | True | False | 3 | 3 |  |
| case_67 | easy | accepted | True | False | 3 | 4 |  |
| case_68 | hard | accepted | True | False | 6 | 10 |  |
| case_70 | easy | accepted | True | False | 2 | 3 |  |
| case_71 | hard | accepted | True | False | 4 | 9 |  |
| case_72 | hard | accepted | True | False | 3 | 8 |  |
| case_73 | hard | accepted | False | False | 5 | 7 | peer_comparability names delivery_1988, which is not a peer ad of this campaign |
| case_74 | easy | accepted | True | False | 3 | 3 |  |
| case_75 | hard | accepted | True | False | 4 | 12 |  |
| case_76 | easy | accepted | True | False | 4 | 5 |  |
| case_77 | hard | accepted | True | False | 4 | 8 |  |
| case_78 | hard | accepted | True | False | 4 | 7 |  |
| case_80 | hard | accepted | False | True | 3 | 6 | the question asks for a test: add a proposed comparison |
| case_81 | easy | accepted | True | False | 3 | 3 |  |
| case_82 | hard | accepted | False | False | 8 | 11 | the proposed test compares different ads (ad_135, ad_136): test one change to one ad (its current version against the changed version), holding everyt |
| case_83 | hard | accepted | False | False | 6 | 9 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_76); you targeted ad_75; the question asks for a test: add a p |
| case_85 | hard | accepted | False | False | 4 | 9 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_97); you targeted ad_174 |
| case_86 | hard | accepted | True | False | 7 | 10 |  |
| case_87 | easy | accepted | True | False | 2 | 3 |  |
| case_88 | hard | accepted | True | False | 7 | 9 |  |
| case_89 | hard | accepted | False | False | 5 | 7 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_33); you targeted ad_153 |
| case_90 | easy | accepted | True | False | 4 | 5 |  |
| case_91 | hard | accepted | False | False | 7 | 8 | the proposed test compares different ads (ad_58, ad_61): test one change to one ad (its current version against the changed version), holding everythi |
| case_93 | hard | accepted | True | False | 5 | 11 |  |
| case_94 | easy | accepted | True | False | 3 | 4 |  |
| case_99 | hard | accepted | True | False | 4 | 6 |  |
| case_100 | hard | accepted | False | True | 5 | 4 | creative reference text "product appears immediately at and is eaten at ; hershey's creme bars (salted caramel and affogato flavors)" is not in the ad |
| case_101 | hard | accepted | False | False | 5 | 10 | creative reference text 'polaroid photo style presentation with handwritten-style font annotations pointing to specific parts of the drink, showing te |
| case_102 | easy | accepted | True | False | 3 | 3 |  |
| case_103 | hard | accepted | False | False | 7 | 12 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_54); you targeted ad_55 |
| case_106 | hard | accepted | True | False | 7 | 13 |  |
| case_107 | hard | accepted | False | False | 5 | 8 | the question asks for a test: add a proposed comparison |
| case_109 | hard | accepted | True | False | 4 | 9 |  |
| case_111 | easy | accepted | True | False | 2 | 2 |  |
| case_112 | hard | accepted | True | False | 5 | 8 |  |
| case_113 | hard | accepted | True | False | 5 | 8 |  |
| case_114 | easy | accepted | True | False | 7 | 7 |  |
| case_115 | easy | accepted | True | False | 3 | 3 |  |
| case_116 | easy | accepted | True | False | 3 | 4 |  |
| case_117 | easy | accepted | True | False | 3 | 3 |  |
| case_118 | easy | accepted | True | False | 2 | 2 |  |
| case_119 | hard | accepted | True | False | 4 | 7 |  |
| case_121 | hard | accepted | True | False | 4 | 6 |  |
| case_122 | hard | accepted | True | False | 4 | 7 |  |
| case_123 | hard | accepted | True | False | 5 | 9 |  |
| case_124 | hard | accepted | True | False | 5 | 12 |  |
| case_126 | hard | accepted | True | False | 4 | 12 |  |
| case_127 | hard | accepted | True | False | 3 | 9 |  |
| case_128 | hard | accepted | False | False | 4 | 7 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_09); you targeted ad_145 |
| case_129 | easy | accepted | True | False | 3 | 3 |  |
| case_131 | hard | accepted | True | False | 4 | 10 |  |
| case_132 | hard | accepted | True | False | 4 | 9 |  |
| case_133 | hard | accepted | True | False | 4 | 7 |  |
| case_134 | hard | accepted | True | False | 3 | 8 |  |
| case_135 | easy | accepted | True | False | 3 | 5 |  |
| case_138 | hard | accepted | False | False | 7 | 11 | the proposed test compares different ads (ad_21, ad_23): test one change to one ad (its current version against the changed version), holding everythi |
| case_139 | easy | accepted | True | False | 3 | 3 |  |
| case_140 | hard | accepted | False | False | 5 | 8 | peer_comparability names ad_113, which is not a peer ad of this campaign |
| case_141 | easy | accepted | True | False | 2 | 4 |  |
| case_142 | hard | accepted | False | False | 5 | 8 | peer_comparability names ad_127, which is not a peer ad of this campaign |
| case_143 | hard | accepted | False | True | 3 | 4 | the proposed test compares different ads (ad_113, ad_114): test one change to one ad (its current version against the changed version), holding everyt |
| case_145 | easy | accepted | True | False | 3 | 4 |  |
| case_147 | easy | accepted | True | False | 3 | 3 |  |
| case_148 | easy | accepted | True | False | 2 | 2 |  |
| case_149 | easy | accepted | True | False | 3 | 3 |  |
| case_150 | easy | accepted | True | False | 3 | 6 |  |
| case_151 | easy | accepted | True | False | 4 | 5 |  |
| case_152 | hard | accepted | True | False | 4 | 8 |  |
| case_153 | hard | accepted | False | False | 5 | 7 | the proposed test compares different ads (ad_54, ad_55): test one change to one ad (its current version against the changed version), holding everythi |
| case_155 | easy | accepted | True | False | 3 | 3 |  |
| case_156 | easy | accepted | True | False | 3 | 4 |  |
| case_157 | hard | accepted | True | False | 5 | 10 |  |
| case_158 | easy | accepted | True | False | 2 | 3 |  |
| case_160 | hard | accepted | False | False | 4 | 6 | creative reference text 'wrapped gifts in red and green boxes with bows, a gold star on top of the christmas tree' is not in the ad copy or in the cre |
| case_161 | hard | accepted | False | False | 5 | 7 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_92); you targeted ad_173; the question asks for a test: add a  |
| case_162 | hard | accepted | True | False | 4 | 7 |  |
| case_164 | easy | accepted | True | False | 3 | 4 |  |
| case_165 | hard | accepted | False | False | 6 | 11 | the proposed test compares different ads (ad_135, ad_136): test one change to one ad (its current version against the changed version), holding everyt |
| case_166 | hard | accepted | True | False | 6 | 9 |  |
| case_168 | hard | accepted | True | False | 4 | 9 |  |
| case_169 | easy | accepted | True | False | 3 | 3 |  |
| case_170 | hard | accepted | True | False | 7 | 11 |  |
| case_171 | hard | accepted | True | False | 8 | 18 |  |
| case_172 | hard | accepted | True | False | 3 | 8 |  |
| case_173 | easy | accepted | True | False | 3 | 3 |  |
| case_175 | easy | accepted | True | False | 3 | 3 |  |
| case_176 | hard | accepted | True | False | 5 | 9 |  |
| case_177 | easy | accepted | True | False | 3 | 3 |  |
| case_178 | easy | accepted | True | False | 3 | 3 |  |
| case_179 | easy | accepted | True | False | 2 | 2 |  |
| case_180 | easy | accepted | True | False | 3 | 3 |  |
| case_182 | hard | accepted | True | False | 3 | 6 |  |
| case_183 | easy | accepted | True | False | 4 | 4 |  |
| case_184 | hard | accepted | False | False | 5 | 8 | arms ['delivery_628', 'delivery_629'] are not arm IDs of ab-test_184 |
| case_188 | hard | accepted | True | False | 5 | 8 |  |
| case_189 | easy | accepted | True | False | 6 | 8 |  |
| case_190 | hard | accepted | True | False | 3 | 8 |  |
| case_191 | easy | accepted | True | False | 3 | 3 |  |
| case_192 | hard | accepted | False | True | 4 | 11 | creative reference text 'open sound technology that they have on these and just so iğun i could listen to my music, but hear everything around' is not |
| case_193 | hard | accepted | True | False | 3 | 8 |  |
| case_195 | hard | accepted | True | False | 6 | 11 |  |
| case_196 | hard | accepted | True | False | 5 | 8 |  |
| case_197 | easy | accepted | True | False | 2 | 4 |  |
| case_198 | hard | accepted | False | False | 5 | 8 | peer_comparability names ad_81, which is not a peer ad of this campaign |
| case_199 | easy | accepted | True | False | 3 | 3 |  |
| case_200 | hard | accepted | False | False | 6 | 6 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_81); you targeted ad_170 |
| case_201 | easy | accepted | True | False | 2 | 2 |  |
| case_202 | easy | accepted | True | False | 3 | 4 |  |
| case_205 | hard | accepted | True | False | 4 | 8 |  |
| case_207 | hard | accepted | True | False | 5 | 11 |  |
| case_208 | easy | accepted | True | False | 3 | 3 |  |
| case_209 | easy | accepted | True | False | 3 | 4 |  |
| case_210 | hard | accepted | False | False | 6 | 12 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_136); you targeted ad_135; the question asks for a test: add a |
| case_211 | easy | accepted | True | False | 3 | 4 |  |
| case_212 | easy | accepted | True | False | 2 | 2 |  |
| case_213 | easy | accepted | True | False | 3 | 3 |  |
| case_214 | easy | accepted | True | False | 6 | 6 |  |
| case_215 | easy | accepted | True | False | 3 | 4 |  |
| case_216 | hard | accepted | True | False | 5 | 12 |  |
| case_217 | hard | accepted | True | False | 4 | 7 |  |
| case_218 | easy | accepted | True | False | 2 | 4 |  |
| case_219 | hard | accepted | False | False | 5 | 6 | the proposed test compares different ads (ad_13, ad_146): test one change to one ad (its current version against the changed version), holding everyth |
| case_221 | hard | accepted | True | False | 7 | 14 |  |
| case_222 | hard | accepted | False | False | 7 | 9 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_50); you targeted ad_159 |
| case_224 | hard | accepted | True | False | 5 | 9 |  |
| case_225 | easy | accepted | True | False | 2 | 2 |  |
| case_226 | easy | accepted | True | False | 3 | 3 |  |
| case_227 | easy | accepted | True | False | 3 | 3 |  |
| case_228 | hard | accepted | False | False | 6 | 13 | arms ['delivery_2091', 'delivery_2090'] are not arm IDs of ab-test_228 |
| case_229 | hard | accepted | True | False | 6 | 9 |  |
| case_231 | easy | accepted | True | False | 2 | 2 |  |
| case_232 | hard | accepted | False | True | 6 | 5 | the question asks for a test: add a proposed comparison; the question asks for a creative change or a test: add the creative recommendation (element,  |
| case_233 | hard | accepted | False | False | 5 | 8 | the proposed test compares different ads (ad_28, ad_29): test one change to one ad (its current version against the changed version), holding everythi |
| case_234 | easy | accepted | True | False | 2 | 2 |  |
| case_235 | hard | accepted | False | False | 7 | 11 | the question asks for a test: add a proposed comparison; the question asks for a creative change or a test: add the creative recommendation (element,  |
| case_236 | hard | accepted | False | False | 10 | 15 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_12); you targeted ad_13 |
| case_237 | hard | accepted | True | False | 4 | 12 |  |
| case_238 | easy | accepted | True | False | 2 | 2 |  |
| case_240 | hard | accepted | True | False | 5 | 6 |  |
| case_241 | hard | accepted | True | False | 4 | 9 |  |
| case_242 | hard | accepted | True | False | 4 | 12 |  |
| case_243 | easy | accepted | True | False | 3 | 3 |  |
| case_244 | hard | accepted | True | False | 3 | 8 |  |
| case_245 | easy | accepted | True | False | 2 | 3 |  |
| case_246 | hard | accepted | True | False | 3 | 9 |  |
| case_247 | easy | accepted | True | False | 4 | 5 |  |
| case_249 | hard | accepted | True | False | 4 | 9 |  |
| case_250 | hard | accepted | False | False | 7 | 9 | the proposed test compares different ads (ad_161, ad_54): test one change to one ad (its current version against the changed version), holding everyth |
| case_251 | hard | accepted | True | False | 5 | 8 |  |
| case_253 | easy | accepted | True | False | 3 | 3 |  |
| case_254 | easy | accepted | True | False | 3 | 3 |  |
| case_255 | easy | accepted | True | False | 4 | 4 |  |
| case_256 | easy | accepted | True | False | 2 | 2 |  |
| case_257 | hard | accepted | True | False | 6 | 10 |  |
| case_258 | easy | accepted | True | False | 3 | 4 |  |
| case_260 | hard | accepted | False | False | 5 | 10 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_47); you targeted ad_46; the question asks for a test: add a p |
| case_261 | easy | accepted | True | False | 2 | 2 |  |
| case_263 | hard | accepted | False | True | 5 | 5 | the question asks for a test: add a proposed comparison; the question asks for a creative change or a test: add the creative recommendation (element,  |
| case_264 | hard | accepted | True | False | 3 | 7 |  |
| case_265 | easy | accepted | True | False | 2 | 2 |  |
| case_266 | easy | accepted | True | False | 2 | 2 |  |
| case_267 | hard | accepted | True | False | 5 | 9 |  |
| case_268 | hard | accepted | True | False | 6 | 12 |  |
| case_270 | easy | accepted | True | False | 2 | 3 |  |
| case_272 | easy | accepted | True | False | 5 | 5 |  |
| case_273 | hard | accepted | False | False | 7 | 9 | peer_comparability names ad_50, which is not a peer ad of this campaign |
| case_274 | hard | accepted | False | False | 4 | 6 | peer_comparability names delivery_2132, which is not a peer ad of this campaign |
| case_275 | hard | accepted | True | False | 4 | 10 |  |
| case_276 | hard | accepted | False | False | 6 | 11 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_46); you targeted ad_47 |
| case_277 | hard | accepted | True | False | 4 | 7 |  |
| case_281 | hard | accepted | False | False | 5 | 9 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_136); you targeted ad_135 |
| case_282 | easy | accepted | True | False | 8 | 10 |  |
| case_283 | hard | accepted | False | False | 7 | 9 | creative reference text 'whatsapp message notification design, smartwatch device, pink background' is not in the ad copy or in the creative descriptio |
| case_285 | hard | accepted | True | False | 4 | 7 |  |
| case_287 | hard | accepted | True | False | 3 | 7 |  |
| case_288 | hard | accepted | True | False | 4 | 6 |  |
| case_289 | easy | accepted | True | False | 5 | 5 |  |
| case_290 | easy | accepted | True | False | 2 | 2 |  |
| case_291 | easy | accepted | True | False | 2 | 3 |  |
| case_293 | easy | accepted | True | False | 2 | 2 |  |
| case_294 | hard | accepted | False | False | 8 | 11 | creative reference text 'check all four devices before you start switching your household. bring four eligible phones and see whether your household q |
| case_295 | easy | accepted | True | False | 3 | 4 |  |
| case_296 | easy | accepted | True | False | 2 | 2 |  |
| case_297 | easy | accepted | True | False | 3 | 4 |  |
| case_298 | easy | accepted | True | False | 2 | 4 |  |
| case_299 | easy | accepted | True | False | 8 | 9 |  |
| case_300 | hard | accepted | False | False | 5 | 8 | the question asks for a test: add a proposed comparison |
| case_302 | hard | accepted | False | False | 10 | 14 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_117); you targeted ad_181 |
| case_303 | hard | accepted | True | False | 3 | 8 |  |
| case_304 | hard | accepted | False | False | 10 | 13 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_123); you targeted ad_124 |
| case_305 | hard | accepted | True | False | 3 | 9 |  |
| case_306 | hard | accepted | True | False | 5 | 9 |  |
| case_307 | easy | accepted | True | False | 3 | 3 |  |
| case_308 | easy | accepted | True | False | 2 | 4 |  |
| case_309 | easy | accepted | True | False | 3 | 4 |  |
| case_311 | easy | accepted | True | False | 3 | 3 |  |
| case_312 | easy | accepted | True | False | 2 | 2 |  |
| case_313 | hard | accepted | False | False | 8 | 11 | the proposed test compares different ads (ad_81, ad_84): test one change to one ad (its current version against the changed version), holding everythi |
| case_314 | hard | accepted | True | False | 4 | 8 |  |
| case_315 | easy | accepted | True | False | 3 | 3 |  |
| case_316 | easy | accepted | True | False | 5 | 5 |  |
| case_317 | hard | accepted | True | False | 4 | 9 |  |
| case_318 | hard | accepted | True | False | 9 | 11 |  |
| case_319 | hard | accepted | False | False | 5 | 7 | the proposed test compares different ads (ad_154, ad_37): test one change to one ad (its current version against the changed version), holding everyth |
| case_320 | hard | accepted | True | False | 5 | 9 |  |
| case_322 | easy | accepted | True | False | 3 | 4 |  |
| case_323 | easy | accepted | True | False | 7 | 10 |  |
| case_325 | hard | accepted | True | False | 3 | 7 |  |
| case_326 | hard | accepted | True | False | 4 | 8 |  |
| case_327 | easy | accepted | True | False | 8 | 9 |  |
| case_328 | hard | accepted | False | False | 5 | 7 | the proposed test compares different ads (ad_117, ad_121): test one change to one ad (its current version against the changed version), holding everyt |
| case_329 | easy | accepted | True | False | 2 | 3 |  |
| case_330 | easy | accepted | True | False | 4 | 5 |  |
| case_331 | hard | accepted | True | False | 8 | 11 |  |
| case_332 | hard | accepted | True | False | 6 | 9 |  |
| case_333 | hard | accepted | True | False | 6 | 12 |  |
| case_334 | easy | accepted | False | False | 3 | 2 | schema: ('evidence_refs', 0, 'source_id'): Field required; schema: ('evidence_refs', 1, 'source_id'): Field required |
| case_335 | easy | accepted | True | False | 9 | 9 |  |
| case_336 | hard | accepted | True | False | 4 | 7 |  |
| case_337 | hard | accepted | False | False | 5 | 8 | the question asks for a test: add a proposed comparison |
| case_339 | easy | accepted | True | False | 3 | 3 |  |
| case_340 | easy | accepted | True | False | 3 | 3 |  |
| case_342 | easy | accepted | True | False | 3 | 3 |  |
| case_343 | easy | accepted | True | False | 3 | 5 |  |
| case_346 | easy | accepted | True | False | 4 | 5 |  |
| case_347 | hard | accepted | True | False | 6 | 8 |  |
| case_348 | easy | accepted | True | False | 2 | 2 |  |
| case_349 | easy | accepted | True | False | 5 | 7 |  |
| case_350 | hard | accepted | False | False | 7 | 11 | peer_comparability names ad_81, which is not a peer ad of this campaign |
| case_351 | easy | accepted | True | False | 2 | 3 |  |
| case_352 | hard | accepted | True | False | 4 | 6 |  |
| case_353 | easy | accepted | True | False | 2 | 2 |  |
| case_354 | hard | accepted | True | False | 4 | 6 |  |
| case_355 | hard | accepted | True | False | 4 | 8 |  |
| case_358 | easy | accepted | False | False | 6 | 6 | a creative recommendation with a reference needs its source: set source_id to the video segment or ad you quoted, or cite it in evidence_refs |
| case_359 | hard | accepted | True | False | 7 | 16 |  |
| case_360 | easy | accepted | True | False | 2 | 2 |  |
| case_361 | easy | accepted | True | False | 2 | 2 |  |
| case_362 | easy | accepted | True | False | 2 | 2 |  |
| case_364 | hard | accepted | True | False | 4 | 7 |  |
| case_365 | easy | accepted | True | False | 5 | 5 |  |
| case_366 | hard | accepted | False | False | 4 | 7 | the question asks for a test: add a proposed comparison; the question asks for a creative change or a test: add the creative recommendation (element,  |
| case_367 | easy | accepted | True | False | 4 | 4 |  |
| case_370 | easy | accepted | True | False | 2 | 2 |  |
| case_371 | hard | accepted | True | False | 3 | 7 |  |
| case_372 | easy | accepted | True | False | 2 | 3 |  |
| case_374 | hard | accepted | False | False | 5 | 8 | the proposed test compares different ads (ad_33, ad_34): test one change to one ad (its current version against the changed version), holding everythi |
| case_375 | hard | accepted | False | False | 6 | 11 | the proposed test compares different ads (ad_113, ad_114): test one change to one ad (its current version against the changed version), holding everyt |
| case_376 | hard | accepted | False | False | 8 | 12 | the question asks for a test: add a proposed comparison |
| case_377 | hard | accepted | True | False | 8 | 15 |  |
| case_378 | hard | accepted | True | False | 5 | 7 |  |
| case_379 | hard | accepted | True | False | 4 | 9 |  |
| case_380 | easy | accepted | True | False | 2 | 2 |  |
| case_382 | easy | accepted | True | False | 2 | 2 |  |
| case_383 | hard | accepted | True | False | 4 | 8 |  |
| case_384 | hard | accepted | True | False | 8 | 13 |  |
| case_385 | easy | accepted | True | False | 4 | 5 |  |
| case_386 | hard | accepted | False | False | 6 | 8 | the proposed test compares different ads (ad_107, ad_108): test one change to one ad (its current version against the changed version), holding everyt |
| case_387 | easy | accepted | True | False | 3 | 3 |  |
| case_388 | hard | accepted | True | False | 5 | 7 |  |
| case_389 | easy | accepted | True | False | 4 | 4 |  |
| case_390 | easy | accepted | True | False | 3 | 3 |  |
| case_391 | hard | accepted | True | False | 3 | 11 |  |
| case_392 | hard | accepted | False | False | 5 | 6 | the proposed test compares different ads (ad_24, ad_25): test one change to one ad (its current version against the changed version), holding everythi |
| case_393 | hard | accepted | True | False | 4 | 9 |  |
| case_394 | hard | accepted | True | False | 4 | 11 |  |
| case_395 | easy | accepted | True | False | 3 | 3 |  |
| case_396 | easy | accepted | True | False | 2 | 2 |  |
| case_397 | hard | accepted | False | False | 6 | 13 | a proposed comparison must have comparison_id null |
| case_398 | easy | accepted | True | False | 3 | 6 |  |
| case_399 | hard | accepted | False | False | 4 | 6 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_123); you targeted ad_182 |
| case_400 | easy | accepted | True | False | 3 | 5 |  |
| case_401 | hard | accepted | True | False | 4 | 8 |  |
| case_402 | hard | accepted | False | False | 5 | 10 | the proposed test compares different ads (ad_67, ad_71): test one change to one ad (its current version against the changed version), holding everythi |
| case_404 | hard | accepted | False | False | 8 | 13 | the proposed test compares different ads (ad_67, ad_70): test one change to one ad (its current version against the changed version), holding everythi |
| case_406 | hard | accepted | True | False | 5 | 11 |  |
| case_407 | hard | accepted | True | False | 5 | 11 |  |
| case_408 | easy | accepted | True | False | 7 | 9 |  |
| case_409 | hard | accepted | True | False | 3 | 7 |  |
| case_411 | hard | accepted | False | False | 7 | 8 | the proposed test compares different ads (ad_171, ad_85): test one change to one ad (its current version against the changed version), holding everyth |
| case_412 | hard | accepted | True | False | 7 | 11 |  |
| case_413 | hard | accepted | True | False | 7 | 10 |  |
| case_414 | hard | accepted | True | False | 4 | 7 |  |
| case_415 | hard | accepted | True | False | 4 | 8 |  |
| case_416 | hard | accepted | False | True | 3 | 5 | schema: ('rationale',): Field required |
| case_417 | easy | accepted | True | False | 2 | 4 |  |
| case_418 | easy | accepted | True | False | 5 | 6 |  |
| case_419 | easy | accepted | True | False | 2 | 2 |  |
| case_421 | easy | accepted | True | False | 3 | 3 |  |
| case_422 | easy | accepted | True | False | 4 | 5 |  |
| case_423 | easy | accepted | True | False | 5 | 7 |  |
| case_424 | hard | accepted | True | False | 5 | 9 |  |
| case_425 | hard | accepted | False | False | 5 | 8 | peer_comparability names ad_97, which is not a peer ad of this campaign |
| case_426 | hard | accepted | True | False | 6 | 13 |  |
| case_427 | hard | accepted | True | False | 8 | 10 |  |
| case_429 | easy | accepted | True | False | 3 | 5 |  |
| case_430 | easy | accepted | False | False | 4 | 6 | schema: ('evidence_refs', 0, 'source_id'): Field required; schema: ('evidence_refs', 1, 'source_id'): Field required; schema: ('evidence_refs', 2, 'so |
| case_431 | easy | accepted | True | False | 3 | 4 |  |
| case_432 | hard | accepted | False | False | 6 | 10 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_23); you targeted ad_21; the question asks for a test: add a p |
| case_433 | hard | accepted | True | False | 5 | 8 |  |
| case_434 | easy | accepted | True | False | 4 | 4 |  |
| case_435 | hard | accepted | True | False | 3 | 9 |  |
| case_436 | easy | accepted | True | False | 2 | 2 |  |
| case_437 | hard | accepted | False | False | 4 | 6 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_127); you targeted ad_183 |
| case_438 | hard | accepted | True | False | 4 | 11 |  |
| case_440 | easy | accepted | True | False | 2 | 3 |  |
| case_441 | easy | accepted | True | False | 2 | 2 |  |
| case_442 | easy | accepted | False | False | 4 | 3 | citation 'booking_menu' does not exist |
| case_443 | easy | accepted | True | False | 2 | 2 |  |
| case_444 | easy | accepted | True | False | 2 | 2 |  |
| case_446 | hard | accepted | True | False | 6 | 9 |  |
| case_447 | easy | accepted | True | False | 3 | 5 |  |
| case_448 | hard | accepted | True | False | 3 | 6 |  |
| case_449 | hard | accepted | True | False | 4 | 7 |  |
| case_450 | easy | accepted | True | False | 4 | 5 |  |
| case_451 | hard | accepted | True | False | 6 | 9 |  |
| case_452 | hard | accepted | False | False | 6 | 11 | creative reference text 'near a participating amul parlour in parbhani? drop in to see the scoops and treats available in store. amul parlour now open |
| case_453 | easy | accepted | True | False | 2 | 2 |  |
| case_454 | hard | accepted | True | False | 4 | 7 |  |
| case_455 | hard | accepted | True | False | 6 | 9 |  |
| case_456 | hard | accepted | True | False | 4 | 16 |  |
| case_457 | hard | accepted | True | False | 3 | 10 |  |
| case_458 | hard | accepted | True | False | 5 | 8 |  |
| case_459 | hard | accepted | True | False | 5 | 9 |  |
| case_460 | easy | accepted | True | False | 3 | 3 |  |
| case_461 | easy | accepted | True | False | 2 | 2 |  |
| case_462 | easy | accepted | True | False | 5 | 6 |  |
| case_463 | easy | accepted | True | False | 3 | 3 |  |
| case_464 | easy | accepted | True | False | 5 | 7 |  |
| case_465 | hard | accepted | False | True | 3 | 6 | the proposed test compares different ads (ad_154, ad_37): test one change to one ad (its current version against the changed version), holding everyth |
| case_466 | easy | accepted | True | False | 3 | 3 |  |
| case_467 | easy | accepted | True | False | 5 | 6 |  |
| case_468 | easy | accepted | True | False | 2 | 3 |  |
| case_469 | hard | accepted | True | False | 4 | 6 |  |
| case_470 | easy | accepted | True | False | 2 | 4 |  |
| case_471 | hard | accepted | True | False | 3 | 7 |  |
| case_472 | easy | accepted | True | False | 2 | 3 |  |
| case_473 | easy | accepted | True | False | 2 | 3 |  |
| case_474 | hard | accepted | True | False | 5 | 7 |  |
| case_477 | easy | accepted | True | False | 2 | 4 |  |
| case_479 | hard | accepted | True | False | 3 | 8 |  |
| case_480 | easy | accepted | True | False | 3 | 3 |  |
| case_481 | easy | accepted | True | False | 3 | 5 |  |
| case_482 | hard | accepted | True | False | 6 | 11 |  |
| case_483 | hard | accepted | True | False | 4 | 7 |  |
| case_484 | easy | accepted | True | False | 2 | 3 |  |
| case_485 | hard | accepted | True | False | 3 | 7 |  |
| case_486 | hard | accepted | True | False | 6 | 8 |  |
| case_487 | easy | accepted | True | False | 3 | 3 |  |
| case_488 | easy | accepted | True | False | 3 | 3 |  |
| case_490 | hard | accepted | False | False | 4 | 8 | creative reference text 'learn more, could the kangoo e-tech electric work for your next route? get a closer look at the van before you book a test dr |
| case_491 | easy | accepted | True | False | 4 | 4 |  |
| case_492 | easy | accepted | True | False | 2 | 4 |  |
| case_494 | hard | accepted | False | False | 4 | 9 | the question asks for a test: add a proposed comparison |
| case_495 | hard | accepted | False | False | 5 | 6 | the proposed test compares different ads (ad_131, ad_132): test one change to one ad (its current version against the changed version), holding everyt |
| case_497 | easy | accepted | True | False | 3 | 3 |  |
| case_498 | easy | accepted | True | False | 3 | 3 |  |
| case_499 | easy | accepted | False | True | 2 | 2 |  |
| case_500 | hard | accepted | False | False | 5 | 8 | the proposed test compares different ads (ad_139, ad_140): test one change to one ad (its current version against the changed version), holding everyt |
| case_501 | hard | accepted | True | False | 6 | 8 |  |
| case_502 | hard | accepted | True | False | 3 | 6 |  |
| case_503 | hard | accepted | False | False | 4 | 8 | creative reference text "run the starter tests before submitting your first agent-change review. run one prompt across multiple models. pick the best  |
| case_505 | easy | accepted | True | False | 2 | 2 |  |
| case_507 | easy | accepted | True | False | 3 | 4 |  |
| case_510 | easy | accepted | True | False | 3 | 3 |  |
| case_512 | easy | accepted | True | False | 2 | 2 |  |
| case_513 | hard | accepted | False | False | 7 | 9 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_102); you targeted ad_101 |
| case_514 | easy | accepted | True | False | 2 | 3 |  |
| case_515 | hard | accepted | True | False | 3 | 5 |  |
| case_516 | hard | accepted | False | False | 7 | 10 | creative reference text 'watch series 12 and the most accurate heart rate sensing in a wearable. (media' is not in the ad copy or in the creative desc |
| case_517 | hard | accepted | True | False | 4 | 8 |  |
| case_518 | easy | accepted | True | False | 3 | 5 |  |
| case_519 | easy | accepted | True | False | 4 | 4 |  |
| case_520 | easy | accepted | True | False | 2 | 3 |  |
| case_521 | easy | accepted | True | False | 3 | 4 |  |
| case_522 | easy | accepted | True | False | 2 | 4 |  |
| case_523 | hard | accepted | False | False | 4 | 6 | the proposed test compares different ads (ad_85, ad_86): test one change to one ad (its current version against the changed version), holding everythi |
| case_525 | hard | accepted | True | False | 4 | 8 |  |
| case_526 | easy | accepted | True | False | 3 | 3 |  |
| case_528 | hard | accepted | True | False | 3 | 7 |  |
| case_529 | easy | accepted | True | False | 3 | 3 |  |
| case_531 | hard | accepted | True | False | 6 | 8 |  |
| case_532 | easy | accepted | True | False | 3 | 4 |  |
| case_533 | hard | accepted | False | False | 8 | 11 | a proposed comparison must have comparison_id null; the proposed test compares different ads (ad_41, ad_45): test one change to one ad (its current ve |
| case_534 | hard | accepted | True | False | 3 | 8 |  |
| case_535 | easy | accepted | True | False | 3 | 3 |  |
| case_536 | hard | accepted | True | False | 5 | 12 |  |
| case_537 | easy | accepted | True | False | 3 | 5 |  |
| case_538 | easy | accepted | True | False | 2 | 3 |  |
| case_539 | hard | accepted | True | False | 4 | 9 |  |
| case_541 | hard | accepted | False | False | 5 | 7 | the proposed test compares different ads (ad_139, ad_187): test one change to one ad (its current version against the changed version), holding everyt |
| case_542 | easy | accepted | True | False | 3 | 5 |  |
| case_543 | easy | accepted | True | False | 3 | 3 |  |
| case_544 | easy | accepted | True | False | 2 | 2 |  |
| case_545 | easy | accepted | True | False | 3 | 3 |  |
| case_546 | easy | accepted | True | False | 3 | 3 |  |
| case_547 | easy | accepted | True | False | 3 | 3 |  |
| case_548 | easy | accepted | True | False | 3 | 3 |  |
| case_550 | hard | accepted | True | False | 3 | 6 |  |
| case_551 | easy | accepted | True | False | 4 | 4 |  |
| case_552 | easy | accepted | False | True | 2 | 2 |  |
| case_553 | easy | accepted | True | False | 3 | 5 |  |
| case_554 | easy | accepted | True | False | 3 | 5 |  |
| case_555 | easy | accepted | True | False | 3 | 4 |  |
| case_556 | easy | accepted | True | False | 3 | 5 |  |
| case_557 | easy | accepted | True | False | 3 | 3 |  |
| case_559 | easy | accepted | True | False | 4 | 4 |  |
| case_561 | hard | accepted | False | False | 4 | 9 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_67); you targeted ad_166 |
| case_562 | easy | accepted | True | False | 5 | 6 |  |
| case_565 | hard | accepted | False | False | 6 | 7 | the question asks for a test: add a proposed comparison |
| case_567 | easy | accepted | True | False | 5 | 5 |  |
| case_568 | easy | accepted | True | False | 3 | 3 |  |
| case_569 | easy | accepted | True | False | 6 | 6 |  |
| case_570 | hard | accepted | True | False | 4 | 8 |  |
| case_571 | hard | accepted | True | False | 5 | 8 |  |
| case_572 | hard | accepted | True | False | 7 | 10 |  |
| case_573 | hard | accepted | True | False | 3 | 7 |  |
| case_574 | easy | accepted | True | False | 2 | 2 |  |
| case_575 | easy | accepted | True | False | 2 | 2 |  |
| case_576 | easy | accepted | True | False | 3 | 3 |  |
| case_577 | easy | accepted | True | False | 2 | 3 |  |
| case_578 | hard | accepted | False | False | 8 | 10 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_108); you targeted ad_107 |
| case_579 | hard | accepted | True | False | 3 | 7 |  |
| case_580 | easy | accepted | True | False | 3 | 3 |  |
| case_581 | hard | accepted | True | False | 6 | 12 |  |
| case_582 | hard | accepted | True | False | 4 | 6 |  |
| case_584 | easy | accepted | True | False | 2 | 2 |  |
| case_585 | easy | accepted | True | False | 2 | 2 |  |
| case_586 | easy | accepted | True | False | 3 | 5 |  |
| case_587 | hard | accepted | True | False | 5 | 9 |  |
| case_588 | hard | accepted | False | False | 6 | 11 | arms ['delivery_2337', 'delivery_2336'] are not arm IDs of ab-test_588 |
| case_589 | easy | accepted | True | False | 3 | 3 |  |
| case_590 | easy | accepted | True | False | 2 | 2 |  |
| case_591 | easy | accepted | True | False | 4 | 5 |  |
| case_592 | hard | accepted | False | False | 5 | 7 | the proposed test compares different ads (ad_75, ad_76): test one change to one ad (its current version against the changed version), holding everythi |
| case_593 | easy | accepted | True | False | 2 | 4 |  |
| case_595 | hard | accepted | True | False | 4 | 8 |  |
| case_596 | hard | accepted | False | True | 3 | 7 | the proposed test compares different ads (ad_156, ad_41): test one change to one ad (its current version against the changed version), holding everyth |
| case_597 | easy | accepted | True | False | 5 | 5 |  |
| case_598 | hard | accepted | True | False | 3 | 7 |  |
| case_599 | hard | accepted | True | False | 3 | 6 |  |
| case_600 | hard | accepted | False | True | 3 | 5 | the proposed test compares different ads (ad_164, ad_63): test one change to one ad (its current version against the changed version), holding everyth |
| case_601 | hard | accepted | True | False | 5 | 10 |  |
| case_602 | easy | accepted | True | False | 4 | 4 |  |
| case_603 | easy | accepted | True | False | 3 | 3 |  |
| case_604 | easy | accepted | True | False | 4 | 4 |  |
| case_605 | easy | accepted | True | False | 3 | 3 |  |
| case_606 | hard | accepted | True | False | 4 | 8 |  |
| case_607 | hard | accepted | False | False | 5 | 7 | peer_comparability names delivery_2356, which is not a peer ad of this campaign |
| case_608 | easy | accepted | True | False | 4 | 5 |  |
| case_609 | easy | accepted | True | False | 8 | 8 |  |
| case_610 | hard | accepted | True | False | 5 | 8 |  |
| case_611 | easy | accepted | True | False | 2 | 3 |  |
| case_612 | hard | accepted | True | False | 3 | 8 |  |
| case_613 | hard | accepted | True | False | 4 | 12 |  |
| case_614 | hard | accepted | True | False | 4 | 8 |  |
| case_617 | easy | accepted | True | False | 5 | 5 |  |
| case_618 | hard | accepted | True | False | 6 | 12 |  |
| case_619 | easy | accepted | True | False | 4 | 4 |  |
| case_620 | easy | accepted | True | False | 3 | 3 |  |
| case_621 | easy | accepted | True | False | 3 | 4 |  |
| case_622 | easy | accepted | True | False | 6 | 7 |  |
| case_624 | easy | accepted | True | False | 2 | 3 |  |
| case_625 | hard | accepted | False | True | 3 | 4 | creative reference text 'renault kangoo van, learn more, could the kangoo e-tech electric work for your next route' is not in the ad copy or in the cr |
| case_626 | easy | accepted | True | False | 3 | 5 |  |
| case_627 | hard | accepted | True | False | 5 | 11 |  |
| case_628 | hard | accepted | True | False | 6 | 11 |  |
| case_629 | easy | accepted | True | False | 2 | 2 |  |
| case_631 | hard | accepted | False | False | 5 | 8 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_97, ad_98); you targeted ad_99 |
| case_632 | hard | accepted | True | False | 5 | 7 |  |
| case_634 | easy | accepted | True | False | 3 | 3 |  |
| case_635 | easy | accepted | True | False | 3 | 5 |  |
| case_638 | hard | accepted | True | False | 4 | 7 |  |
| case_639 | hard | accepted | True | False | 3 | 7 |  |
| case_640 | hard | accepted | True | False | 5 | 7 |  |
| case_641 | hard | accepted | True | False | 4 | 7 |  |
| case_642 | easy | accepted | True | False | 5 | 8 |  |
| case_643 | easy | accepted | True | False | 4 | 7 |  |
