# Agent run

Cases 500 · wall time 770s

| Result | Cases |
|---|---|
| Accepted on the first submission | 395 (79.0%) |
| Accepted after a gate rejection (same model) | 94 |
| Escalated to the backup model (accepted there) | 11 (11) |
| Fallback to the engine row (errors) | 0 (0) |
| Mean model turns / tool calls | 4.9 / 7.8 |

| Model | Input | of which cached | Output | Thinking |
|---|---|---|---|---|
| gemini-3.5-flash-lite | 15,802,412 | 7,639,707 | 395,745 | 1,103,516 |
| gemini-4-hydrogen | 237,358 | 100,286 | 13,341 | 11,612 |

Agent-turn cost $8.89 · $0.0178 per case (creative descriptions are in the usage ledger)

| Case | Route | Outcome | First try | Escalated | Turns | Tools | First gate problems |
|---|---|---|---|---|---|---|---|
| case_36 | easy | accepted | True | False | 4 | 6 |  |
| case_37 | easy | accepted | True | False | 7 | 11 |  |
| case_38 | easy | accepted | True | False | 3 | 4 |  |
| case_41 | hard | accepted | True | False | 5 | 9 |  |
| case_43 | easy | accepted | True | False | 3 | 4 |  |
| case_44 | easy | accepted | True | False | 9 | 15 |  |
| case_46 | hard | accepted | False | False | 6 | 8 | peer_comparability names ad_58, which is not a peer ad of this campaign |
| case_47 | hard | accepted | True | False | 4 | 8 |  |
| case_48 | hard | accepted | False | False | 7 | 9 | arms ['delivery_593', 'delivery_594'] are not arm IDs of ab-test_48 |
| case_49 | easy | accepted | True | False | 4 | 5 |  |
| case_50 | hard | accepted | True | False | 6 | 9 |  |
| case_52 | hard | accepted | False | False | 4 | 8 | a creative recommendation with a reference needs its source: set source_id to the video segment or ad you quoted, or cite it in evidence_refs |
| case_54 | easy | accepted | True | False | 3 | 5 |  |
| case_55 | hard | accepted | False | False | 5 | 8 | creative reference text "planning an ai factory? read the nvidia dgx guide for an overview of the systems and infrastructure choices you'll need to ma |
| case_57 | hard | accepted | True | False | 3 | 6 |  |
| case_58 | hard | accepted | False | False | 8 | 11 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_131); you targeted ad_184 |
| case_59 | easy | accepted | True | False | 5 | 8 |  |
| case_60 | easy | accepted | True | False | 3 | 4 |  |
| case_61 | hard | accepted | False | False | 9 | 12 | your allocation differs from the plan the evidence supports for this objective: re-check which fundable options to include, ties (more confirmed outco |
| case_62 | easy | accepted | True | False | 5 | 7 |  |
| case_63 | easy | accepted | True | False | 3 | 3 |  |
| case_64 | hard | accepted | False | False | 6 | 10 | your allocation differs from the plan the evidence supports for this objective: re-check which fundable options to include, ties (more confirmed outco |
| case_65 | easy | accepted | True | False | 4 | 6 |  |
| case_67 | easy | accepted | True | False | 5 | 8 |  |
| case_68 | hard | accepted | True | False | 4 | 11 |  |
| case_70 | easy | accepted | True | False | 6 | 6 |  |
| case_71 | hard | accepted | False | False | 9 | 13 | a proposed comparison must have comparison_id null |
| case_72 | hard | accepted | True | False | 6 | 12 |  |
| case_73 | hard | accepted | True | False | 6 | 9 |  |
| case_74 | easy | accepted | True | False | 5 | 8 |  |
| case_75 | hard | accepted | False | False | 7 | 11 | a creative recommendation with a reference needs its source: set source_id to the video segment or ad you quoted, or cite it in evidence_refs |
| case_76 | easy | accepted | True | False | 5 | 6 |  |
| case_77 | hard | accepted | True | False | 4 | 10 |  |
| case_78 | hard | accepted | True | False | 4 | 7 |  |
| case_80 | hard | accepted | True | False | 7 | 9 |  |
| case_81 | easy | accepted | True | False | 6 | 8 |  |
| case_82 | hard | accepted | True | False | 8 | 13 |  |
| case_83 | hard | accepted | False | True | 6 | 7 | the question asks for a test: add a proposed comparison; the question asks for a creative change or a test: add the creative recommendation (element,  |
| case_85 | hard | accepted | False | False | 6 | 10 | arms ['delivery_654', 'delivery_655'] are not arm IDs of ab-test_85; the creative recommendation must target a funded ad or the ad in your proposed te |
| case_86 | hard | accepted | True | False | 6 | 16 |  |
| case_87 | easy | accepted | True | False | 4 | 5 |  |
| case_88 | hard | accepted | True | False | 6 | 7 |  |
| case_89 | hard | accepted | False | False | 8 | 11 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_33); you targeted ad_153 |
| case_90 | easy | accepted | True | False | 5 | 7 |  |
| case_91 | hard | accepted | False | False | 6 | 8 | the proposed test compares different ads (ad_58, ad_61): test one change to one ad (its current version against the changed version), holding everythi |
| case_93 | hard | accepted | False | False | 5 | 8 | arms ['delivery_1998', 'delivery_1999'] are not arm IDs of ab-test_93 |
| case_94 | easy | accepted | True | False | 4 | 4 |  |
| case_99 | hard | accepted | True | False | 4 | 9 |  |
| case_100 | hard | accepted | True | False | 5 | 8 |  |
| case_101 | hard | accepted | False | False | 7 | 12 | your allocation differs from the plan the evidence supports for this objective: re-check which fundable options to include, ties (more confirmed outco |
| case_102 | easy | accepted | True | False | 5 | 7 |  |
| case_103 | hard | accepted | False | False | 8 | 10 | your allocation differs from the plan the evidence supports for this objective: re-check which fundable options to include, ties (more confirmed outco |
| case_106 | hard | accepted | True | False | 4 | 8 |  |
| case_107 | hard | accepted | True | False | 4 | 11 |  |
| case_109 | hard | accepted | False | False | 8 | 11 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_61); you targeted ad_58 |
| case_111 | easy | accepted | True | False | 4 | 4 |  |
| case_112 | hard | accepted | True | False | 5 | 8 |  |
| case_113 | hard | accepted | True | False | 8 | 11 |  |
| case_114 | easy | accepted | True | False | 4 | 7 |  |
| case_115 | easy | accepted | True | False | 6 | 8 |  |
| case_116 | easy | accepted | True | False | 3 | 4 |  |
| case_117 | easy | accepted | True | False | 3 | 4 |  |
| case_118 | easy | accepted | True | False | 5 | 6 |  |
| case_119 | hard | accepted | True | False | 4 | 11 |  |
| case_121 | hard | accepted | False | False | 6 | 8 | schema: ('allocations', 0, 'ad_variant_id'): Field required; schema: ('allocations', 1, 'ad_variant_id'): Field required |
| case_122 | hard | accepted | False | True | 4 | 6 | schema: ('allocations', 0, 'ad_variant_id'): Field required |
| case_123 | hard | accepted | True | False | 4 | 8 |  |
| case_124 | hard | accepted | True | False | 6 | 11 |  |
| case_126 | hard | accepted | True | False | 5 | 14 |  |
| case_127 | hard | accepted | True | False | 6 | 11 |  |
| case_128 | hard | accepted | False | False | 5 | 8 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_09); you targeted ad_145 |
| case_129 | easy | accepted | True | False | 5 | 8 |  |
| case_131 | hard | accepted | True | False | 7 | 13 |  |
| case_132 | hard | accepted | True | False | 4 | 6 |  |
| case_133 | hard | accepted | False | False | 8 | 11 | peer_comparability names ad_54, which is not a peer ad of this campaign |
| case_134 | hard | accepted | True | False | 4 | 8 |  |
| case_135 | easy | accepted | True | False | 4 | 6 |  |
| case_138 | hard | accepted | False | False | 7 | 11 | the proposed test compares different ads (ad_21, ad_23): test one change to one ad (its current version against the changed version), holding everythi |
| case_139 | easy | accepted | True | False | 4 | 7 |  |
| case_140 | hard | accepted | False | False | 5 | 8 | peer_comparability names ad_113, which is not a peer ad of this campaign |
| case_141 | easy | accepted | True | False | 4 | 5 |  |
| case_142 | hard | accepted | True | False | 5 | 8 |  |
| case_143 | hard | accepted | True | False | 5 | 8 |  |
| case_145 | easy | accepted | True | False | 6 | 9 |  |
| case_147 | easy | accepted | True | False | 3 | 4 |  |
| case_148 | easy | accepted | True | False | 4 | 4 |  |
| case_149 | easy | accepted | True | False | 4 | 7 |  |
| case_150 | easy | accepted | True | False | 4 | 7 |  |
| case_151 | easy | accepted | True | False | 5 | 6 |  |
| case_152 | hard | accepted | True | False | 4 | 7 |  |
| case_153 | hard | accepted | True | False | 6 | 9 |  |
| case_155 | easy | accepted | True | False | 4 | 5 |  |
| case_156 | easy | accepted | True | False | 6 | 13 |  |
| case_157 | hard | accepted | True | False | 7 | 12 |  |
| case_158 | easy | accepted | True | False | 5 | 8 |  |
| case_160 | hard | accepted | True | False | 6 | 13 |  |
| case_161 | hard | accepted | False | False | 5 | 10 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_92); you targeted ad_173; the question asks for a test: add a  |
| case_162 | hard | accepted | True | False | 4 | 7 |  |
| case_164 | easy | accepted | True | False | 4 | 8 |  |
| case_165 | hard | accepted | True | False | 7 | 12 |  |
| case_166 | hard | accepted | False | False | 4 | 10 | citation 'list_scopes' does not exist |
| case_168 | hard | accepted | False | False | 6 | 9 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_29); you targeted ad_28 |
| case_169 | easy | accepted | True | False | 3 | 4 |  |
| case_170 | hard | accepted | True | False | 4 | 9 |  |
| case_171 | hard | accepted | False | False | 7 | 11 | your allocation differs from the plan the evidence supports for this objective: re-check which fundable options to include, ties (more confirmed outco |
| case_172 | hard | accepted | True | False | 5 | 10 |  |
| case_173 | easy | accepted | True | False | 3 | 4 |  |
| case_175 | easy | accepted | True | False | 3 | 4 |  |
| case_176 | hard | accepted | False | False | 5 | 8 | the proposed test compares different ads (ad_41, ad_42): test one change to one ad (its current version against the changed version), holding everythi |
| case_177 | easy | accepted | True | False | 3 | 3 |  |
| case_178 | easy | accepted | True | False | 3 | 4 |  |
| case_179 | easy | accepted | True | False | 5 | 7 |  |
| case_180 | easy | accepted | True | False | 5 | 6 |  |
| case_182 | hard | accepted | True | False | 5 | 8 |  |
| case_183 | easy | accepted | True | False | 3 | 3 |  |
| case_184 | hard | accepted | True | False | 3 | 8 |  |
| case_188 | hard | accepted | True | False | 5 | 8 |  |
| case_189 | easy | accepted | True | False | 4 | 6 |  |
| case_190 | hard | accepted | True | False | 4 | 10 |  |
| case_191 | easy | accepted | True | False | 6 | 6 |  |
| case_192 | hard | accepted | True | False | 5 | 12 |  |
| case_193 | hard | accepted | True | False | 5 | 9 |  |
| case_195 | hard | accepted | False | False | 7 | 12 | a creative recommendation with a reference needs its source: set source_id to the video segment or ad you quoted, or cite it in evidence_refs |
| case_196 | hard | accepted | True | False | 5 | 9 |  |
| case_197 | easy | accepted | True | False | 3 | 4 |  |
| case_198 | hard | accepted | True | False | 4 | 7 |  |
| case_199 | easy | accepted | True | False | 4 | 6 |  |
| case_200 | hard | accepted | False | False | 8 | 10 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_81); you targeted ad_170 |
| case_201 | easy | accepted | True | False | 3 | 4 |  |
| case_202 | easy | accepted | True | False | 4 | 5 |  |
| case_205 | hard | accepted | False | False | 7 | 10 | the proposed test compares different ads (ad_164, ad_63): test one change to one ad (its current version against the changed version), holding everyth |
| case_207 | hard | accepted | True | False | 9 | 15 |  |
| case_208 | easy | accepted | True | False | 3 | 4 |  |
| case_209 | easy | accepted | True | False | 5 | 6 |  |
| case_210 | hard | accepted | False | False | 7 | 12 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_136); you targeted ad_135; the question asks for a test: add a |
| case_211 | easy | accepted | True | False | 5 | 6 |  |
| case_212 | easy | accepted | True | False | 7 | 13 |  |
| case_213 | easy | accepted | True | False | 3 | 4 |  |
| case_214 | easy | accepted | True | False | 3 | 4 |  |
| case_215 | easy | accepted | True | False | 3 | 4 |  |
| case_216 | hard | accepted | False | False | 5 | 10 | arms ['delivery_2084', 'delivery_2083'] are not arm IDs of ab-test_216 |
| case_217 | hard | accepted | True | False | 5 | 9 |  |
| case_218 | easy | accepted | True | False | 3 | 4 |  |
| case_219 | hard | accepted | False | False | 8 | 11 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_13); you targeted ad_146 |
| case_221 | hard | accepted | True | False | 10 | 15 |  |
| case_222 | hard | accepted | False | False | 7 | 10 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_50); you targeted ad_159 |
| case_224 | hard | accepted | True | False | 5 | 11 |  |
| case_225 | easy | accepted | True | False | 4 | 7 |  |
| case_226 | easy | accepted | True | False | 6 | 6 |  |
| case_227 | easy | accepted | True | False | 5 | 6 |  |
| case_228 | hard | accepted | True | False | 5 | 12 |  |
| case_229 | hard | accepted | True | False | 6 | 11 |  |
| case_231 | easy | accepted | True | False | 3 | 4 |  |
| case_232 | hard | accepted | True | False | 5 | 10 |  |
| case_233 | hard | accepted | True | False | 5 | 8 |  |
| case_234 | easy | accepted | True | False | 3 | 4 |  |
| case_235 | hard | accepted | True | False | 4 | 9 |  |
| case_236 | hard | accepted | True | False | 5 | 9 |  |
| case_237 | hard | accepted | False | False | 7 | 11 | your allocation differs from the plan the evidence supports for this objective: re-check which fundable options to include, ties (more confirmed outco |
| case_238 | easy | accepted | True | False | 5 | 8 |  |
| case_240 | hard | accepted | True | False | 6 | 8 |  |
| case_241 | hard | accepted | False | False | 9 | 13 | ad_211@scope_1186 is funded but ad_210@scope_1186, which is fundable, has a better cost per outcome (8.21 vs 6.07); arms ['delivery_2107', 'delivery_2 |
| case_242 | hard | accepted | True | False | 6 | 15 |  |
| case_243 | easy | accepted | True | False | 4 | 6 |  |
| case_244 | hard | accepted | True | False | 4 | 8 |  |
| case_245 | easy | accepted | True | False | 5 | 7 |  |
| case_246 | hard | accepted | True | False | 4 | 10 |  |
| case_247 | easy | accepted | True | False | 3 | 4 |  |
| case_249 | hard | accepted | True | False | 4 | 10 |  |
| case_250 | hard | accepted | True | False | 4 | 7 |  |
| case_251 | hard | accepted | True | False | 6 | 10 |  |
| case_253 | easy | accepted | True | False | 3 | 4 |  |
| case_254 | easy | accepted | True | False | 5 | 7 |  |
| case_255 | easy | accepted | True | False | 3 | 4 |  |
| case_256 | easy | accepted | True | False | 5 | 7 |  |
| case_257 | hard | accepted | True | False | 8 | 11 |  |
| case_258 | easy | accepted | True | False | 4 | 7 |  |
| case_260 | hard | accepted | False | False | 6 | 10 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_47); you targeted ad_46; the question asks for a test: add a p |
| case_261 | easy | accepted | True | False | 3 | 4 |  |
| case_263 | hard | accepted | False | False | 7 | 12 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_61); you targeted ad_58; the question asks for a test: add a p |
| case_264 | hard | accepted | False | True | 3 | 4 | the proposed test compares different ads (ad_24, ad_25): test one change to one ad (its current version against the changed version), holding everythi |
| case_265 | easy | accepted | True | False | 6 | 8 |  |
| case_266 | easy | accepted | True | False | 5 | 9 |  |
| case_267 | hard | accepted | False | False | 7 | 10 | your allocation differs from the plan the evidence supports for this objective: re-check which fundable options to include, ties (more confirmed outco |
| case_268 | hard | accepted | True | False | 7 | 12 |  |
| case_270 | easy | accepted | True | False | 4 | 4 |  |
| case_272 | easy | accepted | True | False | 4 | 6 |  |
| case_273 | hard | accepted | True | False | 6 | 7 |  |
| case_274 | hard | accepted | True | False | 3 | 6 |  |
| case_275 | hard | accepted | False | True | 3 | 8 | a creative recommendation with a reference needs its source: set source_id to the video segment or ad you quoted, or cite it in evidence_refs |
| case_276 | hard | accepted | True | False | 4 | 6 |  |
| case_277 | hard | accepted | False | False | 5 | 8 | rationale is 648 characters; keep it under 600 |
| case_281 | hard | accepted | True | False | 4 | 11 |  |
| case_282 | easy | accepted | True | False | 5 | 8 |  |
| case_283 | hard | accepted | True | False | 4 | 10 |  |
| case_285 | hard | accepted | False | False | 8 | 12 | peer_comparability names ad_123, which is not a peer ad of this campaign |
| case_287 | hard | accepted | True | False | 4 | 7 |  |
| case_288 | hard | accepted | True | False | 4 | 8 |  |
| case_289 | easy | accepted | True | False | 3 | 4 |  |
| case_290 | easy | accepted | False | False | 5 | 8 | schema: ('rationale',): Field required |
| case_291 | easy | accepted | True | False | 5 | 8 |  |
| case_293 | easy | accepted | False | False | 6 | 6 | the booking-menu items you funded are not the best feasible combination for the objective: price each combination with fill_budget(menu_items=...) and |
| case_294 | hard | accepted | False | True | 3 | 7 | the question asks for a test: add a proposed comparison |
| case_295 | easy | accepted | True | False | 3 | 4 |  |
| case_296 | easy | accepted | True | False | 7 | 11 |  |
| case_297 | easy | accepted | True | False | 3 | 4 |  |
| case_298 | easy | accepted | True | False | 4 | 7 |  |
| case_299 | easy | accepted | True | False | 4 | 5 |  |
| case_300 | hard | accepted | True | False | 5 | 9 |  |
| case_302 | hard | accepted | False | False | 5 | 10 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_117); you targeted ad_181 |
| case_303 | hard | accepted | False | False | 5 | 7 | creative reference text 'swipe inventory is signed for the full stack leatherette gallery. start on the card showing several case colors and keep a la |
| case_304 | hard | accepted | False | False | 10 | 12 | your allocation differs from the plan the evidence supports for this objective: re-check which fundable options to include, ties (more confirmed outco |
| case_305 | hard | accepted | True | False | 4 | 8 |  |
| case_306 | hard | accepted | True | False | 4 | 8 |  |
| case_307 | easy | accepted | True | False | 6 | 9 |  |
| case_308 | easy | accepted | True | False | 3 | 4 |  |
| case_309 | easy | accepted | True | False | 8 | 11 |  |
| case_311 | easy | accepted | True | False | 4 | 7 |  |
| case_312 | easy | accepted | True | False | 5 | 8 |  |
| case_313 | hard | accepted | True | False | 5 | 9 |  |
| case_314 | hard | accepted | True | False | 7 | 9 |  |
| case_315 | easy | accepted | True | False | 5 | 6 |  |
| case_316 | easy | accepted | True | False | 4 | 4 |  |
| case_317 | hard | accepted | False | False | 8 | 8 | a creative recommendation with a reference needs its source: set source_id to the video segment or ad you quoted, or cite it in evidence_refs |
| case_318 | hard | accepted | True | False | 4 | 6 |  |
| case_319 | hard | accepted | False | False | 5 | 8 | the proposed test compares different ads (ad_154, ad_37): test one change to one ad (its current version against the changed version), holding everyth |
| case_320 | hard | accepted | True | False | 7 | 12 |  |
| case_322 | easy | accepted | True | False | 3 | 3 |  |
| case_323 | easy | accepted | True | False | 5 | 7 |  |
| case_325 | hard | accepted | True | False | 5 | 7 |  |
| case_326 | hard | accepted | False | True | 4 | 5 | your allocation differs from the plan the evidence supports for this objective: re-check which fundable options to include, ties (more confirmed outco |
| case_327 | easy | accepted | True | False | 4 | 7 |  |
| case_328 | hard | accepted | True | False | 6 | 11 |  |
| case_329 | easy | accepted | True | False | 4 | 6 |  |
| case_330 | easy | accepted | True | False | 5 | 8 |  |
| case_331 | hard | accepted | True | False | 5 | 12 |  |
| case_332 | hard | accepted | False | False | 6 | 11 | citation 'ad_limit_546' does not exist; citation 'ad_limit_547' does not exist; the proposed test compares different ads (ad_46, ad_47): test one chan |
| case_333 | hard | accepted | True | False | 9 | 13 |  |
| case_334 | easy | accepted | True | False | 6 | 9 |  |
| case_335 | easy | accepted | True | False | 5 | 7 |  |
| case_336 | hard | accepted | True | False | 4 | 7 |  |
| case_337 | hard | accepted | True | False | 8 | 10 |  |
| case_339 | easy | accepted | True | False | 3 | 4 |  |
| case_340 | easy | accepted | True | False | 3 | 4 |  |
| case_342 | easy | accepted | True | False | 3 | 4 |  |
| case_343 | easy | accepted | True | False | 7 | 11 |  |
| case_346 | easy | accepted | True | False | 5 | 14 |  |
| case_347 | hard | accepted | True | False | 4 | 8 |  |
| case_348 | easy | accepted | True | False | 3 | 4 |  |
| case_349 | easy | accepted | True | False | 4 | 5 |  |
| case_350 | hard | accepted | True | False | 4 | 7 |  |
| case_351 | easy | accepted | True | False | 4 | 5 |  |
| case_352 | hard | accepted | True | False | 5 | 8 |  |
| case_353 | easy | accepted | True | False | 4 | 7 |  |
| case_354 | hard | accepted | True | False | 5 | 8 |  |
| case_355 | hard | accepted | True | False | 5 | 6 |  |
| case_358 | easy | accepted | True | False | 4 | 6 |  |
| case_359 | hard | accepted | True | False | 5 | 11 |  |
| case_360 | easy | accepted | True | False | 3 | 4 |  |
| case_361 | easy | accepted | True | False | 3 | 3 |  |
| case_362 | easy | accepted | True | False | 3 | 4 |  |
| case_364 | hard | accepted | True | False | 4 | 7 |  |
| case_365 | easy | accepted | True | False | 3 | 4 |  |
| case_366 | hard | accepted | True | False | 4 | 10 |  |
| case_367 | easy | accepted | True | False | 7 | 8 |  |
| case_370 | easy | accepted | True | False | 5 | 7 |  |
| case_371 | hard | accepted | True | False | 4 | 11 |  |
| case_372 | easy | accepted | True | False | 3 | 4 |  |
| case_374 | hard | accepted | True | False | 5 | 8 |  |
| case_375 | hard | accepted | False | True | 3 | 5 | the proposed test compares different ads (ad_113, ad_114): test one change to one ad (its current version against the changed version), holding everyt |
| case_376 | hard | accepted | True | False | 3 | 10 |  |
| case_377 | hard | accepted | True | False | 5 | 12 |  |
| case_378 | hard | accepted | True | False | 5 | 8 |  |
| case_379 | hard | accepted | False | False | 7 | 11 | a proposed comparison must have comparison_id null; creative reference text 'apple laptop, man wearing a dark sweater, office setting' is not in the a |
| case_380 | easy | accepted | True | False | 4 | 5 |  |
| case_382 | easy | accepted | True | False | 4 | 5 |  |
| case_383 | hard | accepted | True | False | 5 | 8 |  |
| case_384 | hard | accepted | True | False | 4 | 9 |  |
| case_385 | easy | accepted | False | False | 7 | 7 | schema: ('rationale',): Field required |
| case_386 | hard | accepted | True | False | 5 | 9 |  |
| case_387 | easy | accepted | True | False | 5 | 5 |  |
| case_388 | hard | accepted | True | False | 4 | 8 |  |
| case_389 | easy | accepted | True | False | 5 | 6 |  |
| case_390 | easy | accepted | True | False | 5 | 7 |  |
| case_391 | hard | accepted | True | False | 5 | 12 |  |
| case_392 | hard | accepted | False | False | 8 | 12 | creative reference text "building apis in financial services? get the finserv edition of postman's guide to managing api sprawl and unexpected changes |
| case_393 | hard | accepted | False | False | 5 | 8 | the proposed test compares different ads (ad_01, ad_144): test one change to one ad (its current version against the changed version), holding everyth |
| case_394 | hard | accepted | False | False | 7 | 12 | arms ['delivery_1690', 'delivery_1689'] are not arm IDs of ab-test_394 |
| case_395 | easy | accepted | True | False | 3 | 3 |  |
| case_396 | easy | accepted | True | False | 3 | 4 |  |
| case_397 | hard | accepted | True | False | 8 | 15 |  |
| case_398 | easy | accepted | True | False | 4 | 5 |  |
| case_399 | hard | accepted | False | False | 7 | 11 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_123); you targeted ad_182 |
| case_400 | easy | accepted | True | False | 4 | 5 |  |
| case_401 | hard | accepted | True | False | 6 | 10 |  |
| case_402 | hard | accepted | True | False | 5 | 9 |  |
| case_404 | hard | accepted | True | False | 5 | 10 |  |
| case_406 | hard | accepted | False | False | 7 | 12 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_114); you targeted ad_113 |
| case_407 | hard | accepted | False | False | 9 | 14 | your allocation differs from the plan the evidence supports for this objective: re-check which fundable options to include, ties (more confirmed outco |
| case_408 | easy | accepted | True | False | 3 | 3 |  |
| case_409 | hard | accepted | False | False | 5 | 8 | arms ['delivery_2238', 'delivery_2239'] are not arm IDs of ab-test_409; the question asks for a test: add a proposed comparison |
| case_411 | hard | accepted | True | False | 5 | 8 |  |
| case_412 | hard | accepted | False | False | 8 | 10 | a creative recommendation with a reference needs its source: set source_id to the video segment or ad you quoted, or cite it in evidence_refs |
| case_413 | hard | accepted | False | False | 5 | 6 | peer_comparability names ad_127, which is not a peer ad of this campaign |
| case_414 | hard | accepted | True | False | 8 | 13 |  |
| case_415 | hard | accepted | True | False | 5 | 10 |  |
| case_416 | hard | accepted | True | False | 8 | 14 |  |
| case_417 | easy | accepted | True | False | 3 | 4 |  |
| case_418 | easy | accepted | True | False | 4 | 6 |  |
| case_419 | easy | accepted | True | False | 5 | 8 |  |
| case_421 | easy | accepted | True | False | 7 | 8 |  |
| case_422 | easy | accepted | True | False | 3 | 3 |  |
| case_423 | easy | accepted | False | False | 6 | 8 | schema: ('rationale',): Field required |
| case_424 | hard | accepted | False | False | 5 | 10 | a creative recommendation with a reference needs its source: set source_id to the video segment or ad you quoted, or cite it in evidence_refs |
| case_425 | hard | accepted | False | False | 6 | 7 | peer_comparability names ad_97, which is not a peer ad of this campaign |
| case_426 | hard | accepted | True | False | 7 | 10 |  |
| case_427 | hard | accepted | True | False | 5 | 11 |  |
| case_429 | easy | accepted | True | False | 3 | 4 |  |
| case_430 | easy | accepted | True | False | 3 | 4 |  |
| case_431 | easy | accepted | True | False | 3 | 4 |  |
| case_432 | hard | accepted | False | False | 7 | 11 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_23); you targeted ad_21; the question asks for a test: add a p |
| case_433 | hard | accepted | True | False | 5 | 9 |  |
| case_434 | easy | accepted | True | False | 3 | 4 |  |
| case_435 | hard | accepted | True | False | 5 | 12 |  |
| case_436 | easy | accepted | True | False | 5 | 6 |  |
| case_437 | hard | accepted | False | False | 4 | 8 | the creative recommendation must target a funded ad or the ad in your proposed test (ad_127); you targeted ad_183 |
| case_438 | hard | accepted | False | False | 5 | 8 | the proposed test compares different ads (ad_163, ad_61): test one change to one ad (its current version against the changed version), holding everyth |
| case_440 | easy | accepted | True | False | 3 | 4 |  |
| case_441 | easy | accepted | True | False | 4 | 8 |  |
| case_442 | easy | accepted | False | False | 8 | 6 | the booking-menu items you funded are not the best feasible combination for the objective: price each combination with fill_budget(menu_items=...) and |
| case_443 | easy | accepted | True | False | 5 | 5 |  |
| case_444 | easy | accepted | True | False | 7 | 11 |  |
| case_446 | hard | accepted | True | False | 6 | 10 |  |
| case_447 | easy | accepted | True | False | 3 | 4 |  |
| case_448 | hard | accepted | False | False | 6 | 10 | peer_comparability names ad_97, which is not a peer ad of this campaign |
| case_449 | hard | accepted | True | False | 5 | 8 |  |
| case_450 | easy | accepted | True | False | 5 | 6 |  |
| case_451 | hard | accepted | True | False | 9 | 13 |  |
| case_452 | hard | accepted | False | False | 9 | 13 | your allocation differs from the plan the evidence supports for this objective: re-check which fundable options to include, ties (more confirmed outco |
| case_453 | easy | accepted | True | False | 3 | 5 |  |
| case_454 | hard | accepted | False | False | 5 | 9 | creative reference text 'iphone-trade-in-1446205074020714.jpg: silver color finish, triple camera setup on the back, dynamic island on the front scree |
| case_455 | hard | accepted | True | False | 4 | 9 |  |
| case_456 | hard | accepted | True | False | 4 | 10 |  |
| case_457 | hard | accepted | True | False | 5 | 13 |  |
| case_458 | hard | accepted | True | False | 4 | 8 |  |
| case_459 | hard | accepted | False | False | 6 | 10 | a creative recommendation with a reference needs its source: set source_id to the video segment or ad you quoted, or cite it in evidence_refs |
| case_460 | easy | accepted | True | False | 4 | 5 |  |
| case_461 | easy | accepted | True | False | 4 | 5 |  |
| case_462 | easy | accepted | True | False | 4 | 6 |  |
| case_463 | easy | accepted | True | False | 7 | 12 |  |
| case_464 | easy | accepted | True | False | 6 | 8 |  |
| case_465 | hard | accepted | False | True | 3 | 5 | the proposed test compares different ads (ad_154, ad_37): test one change to one ad (its current version against the changed version), holding everyth |
| case_466 | easy | accepted | True | False | 3 | 3 |  |
| case_467 | easy | accepted | True | False | 3 | 3 |  |
| case_468 | easy | accepted | True | False | 5 | 8 |  |
| case_469 | hard | accepted | True | False | 4 | 8 |  |
| case_470 | easy | accepted | True | False | 7 | 14 |  |
| case_471 | hard | accepted | False | False | 5 | 8 | arms ['delivery_561', 'delivery_562'] are not arm IDs of ab-test_471 |
| case_472 | easy | accepted | True | False | 4 | 7 |  |
| case_473 | easy | accepted | True | False | 4 | 5 |  |
| case_474 | hard | accepted | True | False | 5 | 10 |  |
| case_477 | easy | accepted | True | False | 4 | 8 |  |
| case_479 | hard | accepted | True | False | 4 | 10 |  |
| case_480 | easy | accepted | True | False | 3 | 3 |  |
| case_481 | easy | accepted | True | False | 3 | 4 |  |
| case_482 | hard | accepted | True | False | 4 | 6 |  |
| case_483 | hard | accepted | False | False | 7 | 8 | peer_comparability names ad_67, which is not a peer ad of this campaign |
| case_484 | easy | accepted | True | False | 5 | 5 |  |
| case_485 | hard | accepted | True | False | 4 | 7 |  |
| case_486 | hard | accepted | False | False | 6 | 8 | a creative recommendation with a reference needs its source: set source_id to the video segment or ad you quoted, or cite it in evidence_refs |
| case_487 | easy | accepted | True | False | 4 | 7 |  |
| case_488 | easy | accepted | True | False | 3 | 4 |  |
| case_490 | hard | accepted | True | False | 6 | 8 |  |
| case_491 | easy | accepted | True | False | 3 | 4 |  |
| case_492 | easy | accepted | True | False | 3 | 4 |  |
| case_494 | hard | accepted | True | False | 6 | 9 |  |
| case_495 | hard | accepted | False | False | 6 | 11 | the amounts are not what fill_budget computes for your order: submit fill_budget's amounts |
| case_497 | easy | accepted | True | False | 4 | 5 |  |
| case_498 | easy | accepted | True | False | 6 | 8 |  |
| case_499 | easy | accepted | True | False | 4 | 5 |  |
| case_500 | hard | accepted | True | False | 9 | 14 |  |
| case_501 | hard | accepted | True | False | 5 | 7 |  |
| case_502 | hard | accepted | True | False | 4 | 7 |  |
| case_503 | hard | accepted | True | False | 4 | 9 |  |
| case_505 | easy | accepted | True | False | 4 | 5 |  |
| case_507 | easy | accepted | True | False | 4 | 4 |  |
| case_510 | easy | accepted | True | False | 4 | 5 |  |
| case_512 | easy | accepted | True | False | 4 | 7 |  |
| case_513 | hard | accepted | False | False | 6 | 11 | creative reference text "tiramisu-teas-1-1714832280077078-02.jpg, 1 tea'ramisu matcha latte, 2 tea'ramisu matcha latte with cap" is not in the ad copy |
| case_514 | easy | accepted | True | False | 5 | 7 |  |
| case_515 | hard | accepted | True | False | 6 | 13 |  |
| case_516 | hard | accepted | False | True | 5 | 6 | your allocation differs from the plan the evidence supports for this objective: re-check which fundable options to include, ties (more confirmed outco |
| case_517 | hard | accepted | False | False | 9 | 11 | peer_comparability names ad_33, which is not a peer ad of this campaign |
| case_518 | easy | accepted | True | False | 5 | 10 |  |
| case_519 | easy | accepted | True | False | 4 | 5 |  |
| case_520 | easy | accepted | True | False | 3 | 4 |  |
| case_521 | easy | accepted | True | False | 3 | 3 |  |
| case_522 | easy | accepted | True | False | 5 | 7 |  |
| case_523 | hard | accepted | True | False | 8 | 12 |  |
| case_525 | hard | accepted | True | False | 6 | 13 |  |
| case_526 | easy | accepted | True | False | 4 | 6 |  |
| case_528 | hard | accepted | True | False | 4 | 8 |  |
| case_529 | easy | accepted | False | False | 7 | 7 | schema: ('allocations', 0, 'ad_variant_id'): Field required; schema: ('allocations', 1, 'ad_variant_id'): Field required |
| case_531 | hard | accepted | True | False | 4 | 8 |  |
| case_532 | easy | accepted | True | False | 5 | 7 |  |
| case_533 | hard | accepted | True | False | 6 | 11 |  |
| case_534 | hard | accepted | False | False | 7 | 8 | peer_comparability names delivery_2308, which is not a peer ad of this campaign |
| case_535 | easy | accepted | True | False | 4 | 4 |  |
| case_536 | hard | accepted | False | False | 5 | 9 | arms ['delivery_2310', 'delivery_2309'] are not arm IDs of ab-test_536 |
| case_537 | easy | accepted | True | False | 3 | 4 |  |
| case_538 | easy | accepted | True | False | 3 | 4 |  |
| case_539 | hard | accepted | True | False | 4 | 8 |  |
| case_541 | hard | accepted | True | False | 5 | 8 |  |
| case_542 | easy | accepted | True | False | 5 | 8 |  |
| case_543 | easy | accepted | True | False | 4 | 5 |  |
| case_544 | easy | accepted | True | False | 4 | 6 |  |
| case_545 | easy | accepted | True | False | 8 | 8 |  |
| case_546 | easy | accepted | True | False | 3 | 4 |  |
| case_547 | easy | accepted | True | False | 4 | 6 |  |
| case_548 | easy | accepted | True | False | 3 | 3 |  |
| case_550 | hard | accepted | False | False | 6 | 8 | arms ['delivery_529', 'delivery_530'] are not arm IDs of ab-test_550 |
| case_551 | easy | accepted | True | False | 5 | 6 |  |
| case_552 | easy | accepted | True | False | 4 | 6 |  |
| case_553 | easy | accepted | True | False | 4 | 5 |  |
| case_554 | easy | accepted | True | False | 4 | 4 |  |
| case_555 | easy | accepted | True | False | 5 | 7 |  |
| case_556 | easy | accepted | True | False | 4 | 9 |  |
| case_557 | easy | accepted | True | False | 4 | 5 |  |
| case_559 | easy | accepted | True | False | 5 | 7 |  |
| case_561 | hard | accepted | False | True | 3 | 7 | a creative recommendation with a reference needs its source: set source_id to the video segment or ad you quoted, or cite it in evidence_refs |
| case_562 | easy | accepted | True | False | 5 | 5 |  |
| case_565 | hard | accepted | False | False | 7 | 10 | the question asks for a test: add a proposed comparison |
| case_567 | easy | accepted | True | False | 4 | 6 |  |
| case_568 | easy | accepted | True | False | 4 | 4 |  |
| case_569 | easy | accepted | True | False | 5 | 7 |  |
| case_570 | hard | accepted | True | False | 4 | 8 |  |
| case_571 | hard | accepted | False | False | 6 | 12 | creative reference text 'a man dressed in a postal uniform stands inside a purple booth labeled \\"cadbury secret santa postal service\\" and holds up |
| case_572 | hard | accepted | False | False | 5 | 6 | the question asks for a creative change or a test: add the creative recommendation (element, proposed change, reference) behind it |
| case_573 | hard | accepted | True | False | 4 | 6 |  |
| case_574 | easy | accepted | True | False | 5 | 10 |  |
| case_575 | easy | accepted | True | False | 5 | 8 |  |
| case_576 | easy | accepted | True | False | 5 | 5 |  |
| case_577 | easy | accepted | True | False | 6 | 8 |  |
| case_578 | hard | accepted | True | False | 7 | 13 |  |
| case_579 | hard | accepted | True | False | 3 | 8 |  |
| case_580 | easy | accepted | True | False | 4 | 4 |  |
| case_581 | hard | accepted | True | False | 6 | 10 |  |
| case_582 | hard | accepted | False | False | 4 | 6 | peer_comparability names ad_72, which is not a peer ad of this campaign |
| case_584 | easy | accepted | True | False | 5 | 8 |  |
| case_585 | easy | accepted | True | False | 3 | 5 |  |
| case_586 | easy | accepted | True | False | 3 | 4 |  |
| case_587 | hard | accepted | True | False | 5 | 6 |  |
| case_588 | hard | accepted | True | False | 4 | 9 |  |
| case_589 | easy | accepted | True | False | 3 | 4 |  |
| case_590 | easy | accepted | True | False | 3 | 3 |  |
| case_591 | easy | accepted | True | False | 5 | 10 |  |
| case_592 | hard | accepted | True | False | 6 | 11 |  |
| case_593 | easy | accepted | True | False | 4 | 4 |  |
| case_595 | hard | accepted | True | False | 7 | 12 |  |
| case_596 | hard | accepted | False | True | 4 | 6 | the proposed test compares different ads (ad_156, ad_41): test one change to one ad (its current version against the changed version), holding everyth |
| case_597 | easy | accepted | True | False | 5 | 7 |  |
| case_598 | hard | accepted | False | False | 7 | 10 | citation 'estimate_test' does not exist |
| case_599 | hard | accepted | True | False | 5 | 11 |  |
| case_600 | hard | accepted | False | False | 6 | 7 | the proposed test compares different ads (ad_164, ad_63): test one change to one ad (its current version against the changed version), holding everyth |
| case_601 | hard | accepted | False | False | 6 | 9 | a creative recommendation with a reference needs its source: set source_id to the video segment or ad you quoted, or cite it in evidence_refs |
| case_602 | easy | accepted | True | False | 3 | 4 |  |
| case_603 | easy | accepted | True | False | 3 | 4 |  |
| case_604 | easy | accepted | True | False | 4 | 7 |  |
| case_605 | easy | accepted | True | False | 3 | 4 |  |
| case_606 | hard | accepted | False | False | 7 | 7 | peer_comparability names ad_50, which is not a peer ad of this campaign |
| case_607 | hard | accepted | True | False | 4 | 6 |  |
| case_608 | easy | accepted | True | False | 3 | 3 |  |
| case_609 | easy | accepted | True | False | 5 | 6 |  |
| case_610 | hard | accepted | True | False | 5 | 9 |  |
| case_611 | easy | accepted | True | False | 3 | 4 |  |
| case_612 | hard | accepted | False | False | 6 | 13 | arms ['delivery_2361', 'delivery_2360'] are not arm IDs of ab-test_612 |
| case_613 | hard | accepted | True | False | 4 | 8 |  |
| case_614 | hard | accepted | False | False | 6 | 9 | your allocation differs from the plan the evidence supports for this objective: re-check which fundable options to include, ties (more confirmed outco |
| case_617 | easy | accepted | True | False | 4 | 6 |  |
| case_618 | hard | accepted | False | False | 7 | 9 | the proposed test compares different ads (ad_41, ad_45): test one change to one ad (its current version against the changed version), holding everythi |
| case_619 | easy | accepted | True | False | 6 | 8 |  |
| case_620 | easy | accepted | True | False | 3 | 4 |  |
| case_621 | easy | accepted | True | False | 6 | 7 |  |
| case_622 | easy | accepted | True | False | 4 | 5 |  |
| case_624 | easy | accepted | True | False | 5 | 7 |  |
| case_625 | hard | accepted | False | False | 10 | 12 | your allocation differs from the plan the evidence supports for this objective: re-check which fundable options to include, ties (more confirmed outco |
| case_626 | easy | accepted | True | False | 4 | 8 |  |
| case_627 | hard | accepted | True | False | 6 | 13 |  |
| case_628 | hard | accepted | False | False | 6 | 9 | the proposed test compares different ads (ad_81, ad_84): test one change to one ad (its current version against the changed version), holding everythi |
| case_629 | easy | accepted | True | False | 4 | 6 |  |
| case_631 | hard | accepted | True | False | 5 | 10 |  |
| case_632 | hard | accepted | False | False | 6 | 8 | arms ['delivery_625', 'delivery_626'] are not arm IDs of ab-test_632 |
| case_634 | easy | accepted | True | False | 4 | 7 |  |
| case_635 | easy | accepted | True | False | 4 | 7 |  |
| case_638 | hard | accepted | True | False | 4 | 9 |  |
| case_639 | hard | accepted | True | False | 4 | 8 |  |
| case_640 | hard | accepted | True | False | 4 | 6 |  |
| case_641 | hard | accepted | True | False | 4 | 8 |  |
| case_642 | easy | accepted | True | False | 5 | 7 |  |
| case_643 | easy | accepted | True | False | 7 | 10 |  |
