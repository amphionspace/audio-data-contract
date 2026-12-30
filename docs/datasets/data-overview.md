# 数据总览

当前登记 **419 个数据集**；另有 **33 个下载来源声明**和 **1 个训练混合配方**。登记不代表本机文件已齐备。

时长取单个版本的最大值，不跨版本相加；≈ 为参考表或估算值，— 为暂无完整时长。各版本的时长、说明、COS 地址和质量证据见[版本明细](data-versions.md)。

COS 列：

- 快照 20260914：`cos://amphion-audio-backup-1373259071/audio-data-contract/v1/full-catalog-20260914/`
- 快照 20260918：`cos://amphion-audio-backup-1373259071/audio-data-contract/v1/batches/dingqiao-meeting-20260918/`
- 快照 20260921：`cos://amphion-audio-backup-1373259071/audio-data-contract/v1/batches/police-v6-acceptance-205-20260921/`
- 快照内的文件按内容去重分批存放，要用 [cos_restore.py](../guides/cos-restore.md) 按版本取回；快照只表示该版本纳入了这次同步，文件是否已上传以 `locate` 结果为准。
- 其他地址是桶内目录，可直接 `ab pull`（备份桶 = `amphion-audio-backup-1373259071`、TTS 桶 = `amphion-tts-data-1373259071`）。标“原始数据”的是登记版本所依据的原始文件，取回后还要按来源说明处理。
- 没有：仓库里没有 COS 记录；“部分版本：”表示只有部分版本有。

## 数据规模与登记覆盖

![数据集时长 Top 20](assets/data-duration-top20.svg)

![时长登记覆盖情况](assets/data-duration-coverage.svg)

Top 20 与下表取值相同；覆盖图按数据集计数，至少一个版本有完整时长即算已登记。

## 英文数据

| 数据集 | 语言 | 任务 | 时长（小时） | 简介 | COS |
|---|---|---|---:|---|---|
| [afrispeech_dialog](data-versions.md#afrispeech_dialog) | en | 语音识别 | 7.0 | 非洲口音英语双人对话（含模拟问诊） | 没有 |
| [ami_ihm](data-versions.md#ami_ihm) | en | 语音识别 | 95.5 | AMI 英文会议的近讲耳麦版 | 部分版本：`备份桶:audio-data-contract/datasets/ami_ihm/` |
| [apollo_telephony](data-versions.md#apollo_telephony) | en | 语音识别 | 38.4 | 阿波罗任务真实空地通话（8 kHz） | 没有 |
| [apptek_callcenter](data-versions.md#apptek_callcenter) | en | 语音识别、带说话人标注的语音识别、说话人分段与归属 | 151.1 | 英文多口音客服长对话评测（AppTek） | 没有 |
| [asvspoof2015](data-versions.md#asvspoof2015) | en | deepfake_detection | 232.9 | ASVspoof 2015 欺骗检测语料（伪造检测） | 没有 |
| [asvspoof2019_la](data-versions.md#asvspoof2019_la) | en | deepfake_detection | 24.2 | ASVspoof 2019 逻辑访问训练集（伪造检测） | 没有 |
| [asvspoof5](data-versions.md#asvspoof5) | en | deepfake_detection | 604.0 | ASVspoof 5 训练集（伪造检测） | 没有 |
| [audioset_esc_test](data-versions.md#audioset_esc_test) | en | 背景声场景描述 | 6.8 | AudioSet 背景声场景描述评测集 | 快照 20260914、`备份桶:audio-data-contract/datasets/audioset_esc_test/` |
| [chime4](data-versions.md#chime4) | en | 语音识别 | 10.1 | 四种噪声环境的英文朗读评测集（CHiME-4） | `备份桶:audio-data-contract/datasets/chime4/` |
| [chime6](data-versions.md#chime6) | en | 语音识别、重叠语音检测、带说话人标注的语音识别、说话人分段与归属、目标说话人语音识别 | 174.5 | 家庭聚会英文对话，多通道远场重叠（CHiME-6） | 快照 20260914、`备份桶:audio-data-contract/datasets/chime6/` |
| [common_voice_en](data-versions.md#common_voice_en) | en | 语音识别、热词增强语音识别 | 1,862.7 | Common Voice 英语众包朗读；含清洗、热词、加噪版 | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/` 下 26 个目录 |
| [coraal](data-versions.md#coraal) | en | 语音识别、带说话人标注的语音识别 | 160.9 | 非裔美国英语社会语言学访谈（CORAAL） | 没有 |
| [crema_d](data-versions.md#crema_d) | en | 语音情感识别 | 5.3 | 英文表演情绪语音（CREMA-D） | 没有 |
| [cs_dialogue_en](data-versions.md#cs_dialogue_en) | en | 语音识别、热词增强语音识别 | 26.6 | CS-Dialogue 对话中的纯英文语句 | 快照 20260914、`备份桶:audio-data-contract/datasets/cs_dialogue_en/` |
| [datahive_en_conversations](data-versions.md#datahive_en_conversations) | en | 语音识别、带说话人标注的语音识别、说话人分段与归属 | 5.0 | 美式英语熟人双声道通话（DataHive 公开样本） | 没有 |
| [dfadd](data-versions.md#dfadd) | en | deepfake_detection | 213.3 | DFADD 扩散与流匹配 TTS 伪造训练集 | 没有 |
| [dipco](data-versions.md#dipco) | en | 语音识别、带说话人标注的语音识别、说话人分段与归属 | 6.5 | 家庭晚宴英文对话，近讲与远场阵列（DiPCo） | `备份桶:audio-data-contract/datasets/dipco/` |
| [disfluencyspeech](data-versions.md#disfluencyspeech) | en | 语音合成 | 9.5 | — | 没有 |
| [duplex_cue](data-versions.md#duplex_cue) | en | 语音识别、带说话人标注的语音识别 | 2.0 | 英语双人自然对话分轨（Duplex Cue） | 没有 |
| [earnings21](data-versions.md#earnings21) | en | 语音识别、带说话人标注的语音识别 | 39.3 | 英文上市公司财报电话会议（Earnings-21） | `备份桶:audio-data-contract/datasets/earnings21/` |
| [earnings22](data-versions.md#earnings22) | en | 语音识别、带说话人标注的语音识别 | 119.9 | 多国口音英文财报电话会议（Earnings-22） | 部分版本：`备份桶:audio-data-contract/datasets/earnings22/` |
| [earnings25](data-versions.md#earnings25) | en | 语音识别、带说话人标注的语音识别 | 543.8 | 美股财报电话会议英语（Earnings25） | 没有 |
| [easycom](data-versions.md#easycom) | en | 语音识别、带说话人标注的语音识别 | 6.6 | AR 眼镜嘈杂餐厅多人对话（EasyCom） | 没有 |
| [edacc](data-versions.md#edacc) | en | 语音识别、带说话人标注的语音识别 | 35.6 | 多国口音英语自然对话（EdAcc） | 没有 |
| [emilia2_en_dialogue_diarize](data-versions.md#emilia2_en_dialogue_diarize) | en | 语音识别、diarization、带说话人标注的语音识别 | — | Emilia2 英文对话的说话人日志伪标签 | 没有 |
| [emilia_en](data-versions.md#emilia_en) | en | 语音识别 | 43,624.0 | Emilia 英语野外语音（已清洗） | 快照 20260914 |
| [emotion1200_en](data-versions.md#emotion1200_en) | en | 说话人情感分类、情感与说话风格描述、语音情感识别 | 5.2 | 英文情感识别与描述评测（Emotion1200） | 快照 20260914、`备份桶:audio-data-contract/datasets/` 下 3 个目录 |
| [eurospeech](data-versions.md#eurospeech) | en | 语音识别 | 3,788.3 | 英国议会发言语音（EuroSpeech） | 没有 |
| [fakeorreal_norm](data-versions.md#fakeorreal_norm) | en | deepfake_detection | 47.6 | FoR for-norm 伪造检测训练集 | 没有 |
| [fleurs_en](data-versions.md#fleurs_en) | en | 语音识别 | 10.3 | 多语朗读英语部分（FLEURS） | 快照 20260914、`备份桶:audio-data-contract/datasets/fleurs_en/` |
| [full_duplex_bench](data-versions.md#full_duplex_bench) | en | full_duplex | 6.1 | 全双工英文评测 v1.0 / v1.5 公开子集 | 没有 |
| [gigaspeech](data-versions.md#gigaspeech) | en | 语音识别、diarization、带说话人标注的语音识别 | 10,050.7 | 有声书、播客和 YouTube 英语（GigaSpeech） | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/gigaspeech/` |
| [groundtruth_meetings_en_in](data-versions.md#groundtruth_meetings_en_in) | en | 语音识别、带说话人标注的语音识别、说话人分段与归属 | 15.0 | 印度英语三人会议，房间麦加领夹麦（GroundTruth） | 没有 |
| [hifitts](data-versions.md#hifitts) | en | 语音识别、语音合成 | 291.7 | 英文有声书高保真朗读（Hi-Fi TTS） | `备份桶:audio-data-contract/DATA-TTS-UNIFIED/datasets/hifitts/`、`TTS 桶:HiFiTTS/`（原始数据） |
| [hifitts2](data-versions.md#hifitts2) | en | 语音识别、语音合成 | 35,932.7 | 英文有声书高保真朗读（Hi-Fi TTS 2） | `备份桶:audio-data-contract/DATA-TTS-UNIFIED/datasets/hifitts2/` |
| [icsi](data-versions.md#icsi) | en | 语音识别、说话人分段与归属 | 71.7 | 伯克利 ICSI 英文工作会议（近讲混合音轨） | `备份桶:audio-data-contract/datasets/icsi/` |
| [ielts_speaking](data-versions.md#ielts_speaking) | en | 语音识别 | 19.7 | 英语口语模拟面试录音 | 没有 |
| [iemocap_ser](data-versions.md#iemocap_ser) | en | 语音情感识别 | 1.5 | 英文双人表演对话情感识别评测（IEMOCAP） | 快照 20260914、`备份桶:audio-data-contract/datasets/iemocap_ser/` |
| [krisp_voice_isolation](data-versions.md#krisp_voice_isolation) | en | 语音识别 | 5.6 | 旁边有人说话时的真实录音转写评测（Krisp） | 没有 |
| [legco_speech_en](data-versions.md#legco_speech_en) | en | 语音识别 | 249.6 | 香港立法会会议英语 | 快照 20260914、`备份桶:audio-data-contract/datasets/legco_speech_en/` |
| [libri2mix](data-versions.md#libri2mix) | en | 目标说话人语音识别 | 11.2 | LibriMix 两人混合的目标说话人评测 | 快照 20260914 |
| [libri3mix](data-versions.md#libri3mix) | en | 目标说话人语音识别 | 16.3 | LibriMix 三人混合的目标说话人评测 | 快照 20260914 |
| [libricss](data-versions.md#libricss) | en | 语音识别、重叠语音检测、speech_separation | 10.1 | LibriSpeech 外放录制的模拟会议 | `备份桶:audio-data-contract/datasets/libricss/` |
| [libriheavy](data-versions.md#libriheavy) | en | 语音识别、语音合成 | 51,044.7 | 英文有声书，带标点和大小写（Libriheavy） | `备份桶:audio-data-contract/DATA-TTS-UNIFIED/datasets/libriheavy/` |
| [librimix](data-versions.md#librimix) | en | 目标说话人语音识别 | 6,921.9 | LibriSpeech 混合的目标说话人数据 | 快照 20260914、`备份桶:audio-data-contract/datasets/librimix/` |
| [librimix_test](data-versions.md#librimix_test) | en | 目标说话人语音识别 | — | LibriMix 官方测试 + SpeakerBeam 注册 | `备份桶:audio-data-contract/datasets/librimix_test/` |
| [librisevoc](data-versions.md#librisevoc) | en | deepfake_detection | 242.9 | LibriSeVoc 声码器重合成（伪造检测） | 没有 |
| [librispeech](data-versions.md#librispeech) | en | 语音识别、热词增强语音识别 | 971.6 | 英文有声书朗读（LibriSpeech）；含热词和加噪版 | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/` 下 8 个目录 |
| [librispeechmix](data-versions.md#librispeechmix) | en | 目标说话人语音识别 | — | LibriSpeechMix 官方 TS 测试 | `备份桶:audio-data-contract/datasets/librispeechmix/` |
| [libritts_r](data-versions.md#libritts_r) | en | 语音识别、语音合成 | 583.1 | 英文有声书 TTS 语料，音频经修复（LibriTTS-R） | `备份桶:audio-data-contract/DATA-TTS-UNIFIED/datasets/libritts_r/`、`TTS 桶:LibriTTS-R/`（原始数据） |
| [liva_au_conversations](data-versions.md#liva_au_conversations) | en | 语音识别 | 0.1 | 澳大利亚英语双声道通话样本 | 没有 |
| [ljspeech](data-versions.md#ljspeech) | en | 语音识别、deepfake_detection、语音合成 | 23.9 | LJSpeech 1.1 英语单人朗读（伪造检测真人侧） | 部分版本：`备份桶:audio-data-contract/DATA-TTS-UNIFIED/datasets/ljspeech/`、`TTS 桶:LJSpeech/`（原始数据） |
| [magicdata_multistream_en](data-versions.md#magicdata_multistream_en) | en | 语音识别、带说话人标注的语音识别 | 2.8 | 英文双人自然对话分轨录音（MagicData 样本） | 没有 |
| [magichub_en_children_read](data-versions.md#magichub_en_children_read) | en | 语音识别 | 1.7 | 中国儿童英语朗读（MagicHub） | 没有 |
| [magichub_en_pakistani_read](data-versions.md#magichub_en_pakistani_read) | en | 语音识别 | 4.0 | 巴基斯坦口音英语朗读（MagicHub） | 没有 |
| [magichub_en_telephony_conversation](data-versions.md#magichub_en_telephony_conversation) | en | 语音识别、带说话人标注的语音识别 | 5.1 | 英语电话对话 8 kHz（MagicHub） | 没有 |
| [maryland_bill_hearings](data-versions.md#maryland_bill_hearings) | en | 语音识别 | 95.7 | 马里兰州议会委员会听证英语 | 没有 |
| [meetingbank](data-versions.md#meetingbank) | en | 语音识别、说话人分段与归属 | 3,416.7 | 美国六城市议会会议录音（MeetingBank） | 没有 |
| [meld_ser](data-versions.md#meld_ser) | en | 语音情感识别 | 2.3 | 美剧《老友记》对话情感识别评测（MELD） | 快照 20260914、`备份桶:audio-data-contract/datasets/meld_ser/` |
| [mls](data-versions.md#mls) | en | 语音识别 | 44,691.0 | 英文有声书朗读（MLS 英语） | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/mls/` |
| [msp_podcast_ser](data-versions.md#msp_podcast_ser) | en | 语音情感识别 | — | 英文播客情感识别评测（MSP-Podcast） | 快照 20260914、`备份桶:audio-data-contract/datasets/msp_podcast_ser/` |
| [nonverbaltts](data-versions.md#nonverbaltts) | en | 语音合成 | 17.6 | — | 没有 |
| [notsofar](data-versions.md#notsofar) | en | 语音识别、连续语音分离、diarization、重叠语音检测、带说话人标注的语音识别、说话人分段与归属 | ≈200.0 | 微软英文远场会议，真实录制与模拟（NOTSOFAR） | 快照 20260914、`备份桶:audio-data-contract/datasets/notsofar/`、`备份桶:audio-data-contract/datasets/notsofar_sdm/` |
| [nptel2020](data-versions.md#nptel2020) | en | 语音识别 | 13,358.3 | NPTEL2020 印度英语讲课的双引擎核对标签 | 没有 |
| [open_clinical_conversations](data-versions.md#open_clinical_conversations) | en | 语音识别 | 51.9 | 英文模拟问诊录音合集（含 OSCE 272 场） | 没有 |
| [open_yap](data-versions.md#open_yap) | en | 语音识别、带说话人标注的语音识别 | 8.9 | 熟人之间的英文双声道自然对话样本（Open Yap 1K） | 没有 |
| [otospeech_full_duplex_280h](data-versions.md#otospeech_full_duplex_280h) | en | full_duplex_dialogue | 289.0 | 英语真人双人全双工对话（otoSpeech 280h） | 没有 |
| [otospeech_task_oriented_20h](data-versions.md#otospeech_task_oriented_20h) | en | full_duplex_dialogue | 20.0 | 英语真人双人任务型全双工对话（20h） | 没有 |
| [otospeech_task_oriented_v2](data-versions.md#otospeech_task_oriented_v2) | en | full_duplex_dialogue | 17.4 | 英语真人双人任务型全双工对话（v2） | 没有 |
| [otospeech_video_full_duplex_21h](data-versions.md#otospeech_video_full_duplex_21h) | en | full_duplex_dialogue | 20.7 | 英语真人双人全双工对话带视频（oto） | 没有 |
| [perit_duplex_support](data-versions.md#perit_duplex_support) | en | 语音识别、带说话人标注的语音识别 | 5.1 | 英语客服角色扮演对话双声道（Perit） | 没有 |
| [podcast_fillers](data-versions.md#podcast_fillers) | en | 语音识别、带说话人标注的语音识别 | 145.2 | 英语播客整集（PodcastFillers 音频） | 没有 |
| [primock57](data-versions.md#primock57) | en | 语音识别、带说话人标注的语音识别 | 8.6 | 英文全科医生模拟问诊分轨录音（PriMock57） | 没有 |
| [sbcsae](data-versions.md#sbcsae) | en | 语音识别、带说话人标注的语音识别 | 23.3 | 美式英语自然口语对话（SBCSAE） | 没有 |
| [seamless_interaction](data-versions.md#seamless_interaction) | en | 语音识别、full_duplex_dialogue、带说话人标注的语音识别、说话人分段与归属 | 7,831.5 | 面对面双人对话音视频 dev/test（Seamless） | 没有 |
| [singapore_english](data-versions.md#singapore_english) | en | 语音识别 | 3.9 | 新加坡口音英语（Hugging Face 来源） | 快照 20260914、`备份桶:audio-data-contract/datasets/singapore_english/` |
| [singaporean](data-versions.md#singaporean) | en | 语音识别 | ≈0.2 | 新加坡口音英语小样本 | 快照 20260914、`备份桶:audio-data-contract/datasets/singaporean/` |
| [slr162_noisy_conversation](data-versions.md#slr162_noisy_conversation) | en | 语音识别、带说话人标注的语音识别、说话人分段与归属 | 1.0 | 约 1 小时多人嘈杂环境英语对话（OpenSLR 162） | 没有 |
| [slurp](data-versions.md#slurp) | en | 语音识别 | 57.4 | 英语智能家居口令真人录音（SLURP） | 没有 |
| [spgispeech](data-versions.md#spgispeech) | en | 语音识别 | — | SPGISpeech 1.0 开发集（dev 三分之一） | 没有 |
| [spgispeech2](data-versions.md#spgispeech2) | en | 语音识别、带说话人标注的语音识别 | 3,649.2 | 财报电话会议多说话人英语（SPGISpeech 2.0） | 部分版本：`备份桶:audio-data-contract/datasets/spgispeech2/` |
| [tal100_en](data-versions.md#tal100_en) | en | 语音识别 | 4.8 | TAL 英语语音识别数据 | 快照 20260914、`备份桶:audio-data-contract/datasets/tal100_en/` |
| [tedlium3](data-versions.md#tedlium3) | en | 语音识别 | 458.6 | 英语 TED 演讲第 3 版（TED-LIUM 3） | 没有 |
| [unsupervised_peoples_speech](data-versions.md#unsupervised_peoples_speech) | en | 语音识别 | 32,287.2 | UPS 无标注英语音频（前 300 包） | 没有 |
| [urgent2024](data-versions.md#urgent2024) | en | 语音识别 | — | URGENT 2024 官方验证集（加噪与干净） | 没有 |
| [uwb_atcc](data-versions.md#uwb_atcc) | en | 语音识别 | 13.0 | 捷克空域真实空管通话英语（UWB-ATCC） | 没有 |
| [vctk](data-versions.md#vctk) | en | 语音识别、语音合成 | 82.7 | 多口音英语朗读（VCTK） | `备份桶:audio-data-contract/DATA-TTS-UNIFIED/datasets/vctk/`、`TTS 桶:VCTK/`（原始数据） |
| [voicearena_meetings](data-versions.md#voicearena_meetings) | en | 语音识别、带说话人标注的语音识别、说话人分段与归属 | 1.1 | 美式英语线上多人会议，分轨（Voice Arena） | 没有 |
| [voicebank_demand](data-versions.md#voicebank_demand) | en | speech_enhancement | 10.0 | 语音增强标准集（VoiceBank-DEMAND） | `备份桶:audio-data-contract/datasets/voicebank_demand/` |
| [voicebench](data-versions.md#voicebench) | en | spoken_qa | 10.0 | VoiceBench 语音助手评测（两个子集） | 没有 |
| [voices](data-versions.md#voices) | en | 语音识别 | 27.9 | 真实房间外放的英文远场评测（VOiCES） | `备份桶:audio-data-contract/datasets/voices/` |
| [voxpopuli_en](data-versions.md#voxpopuli_en) | en | 语音识别 | 532.5 | VoxPopuli 英语欧洲议会发言 | 部分版本：`备份桶:audio-data-contract/datasets/voxpopuli_en/` |
| [voxpopuli_unlabelled_en](data-versions.md#voxpopuli_unlabelled_en) | en | 语音识别 | 28,127.5 | 欧洲议会英语会议录音无标注（VoxPopuli） | 没有 |
| [vystadial](data-versions.md#vystadial) | en | 语音识别 | 45.0 | 英语用户打电话给餐馆查询对话系统 | 没有 |

## 中文及粤语数据

| 数据集 | 语言 | 任务 | 时长（小时） | 简介 | COS |
|---|---|---|---:|---|---|
| [3dspeaker](data-versions.md#3dspeaker) | zh | 说话人身份识别、声纹验证 | 1,275.3 | 跨设备、距离和方言的中文声纹数据（3D-Speaker） | 快照 20260914、`备份桶:audio-data-contract/datasets/3dspeaker/` |
| [OpenSLR 159 AISHELL-5](data-versions.md#openslr-159-aishell-5) | zh | 语音识别、带说话人标注的语音识别 | 445.4 | 车内多人中文对话，远场麦克风（AISHELL-5） | `备份桶:audio-data-contract/datasets/aishell5/` |
| [add2023_track1_2](data-versions.md#add2023_track1_2) | zh | deepfake_detection | 23.7 | ADD 2023 赛道 1.2 训练集（伪造检测） | 没有 |
| [add2023_track3](data-versions.md#add2023_track3) | zh | deepfake_detection | 34.9 | ADD 2023 赛道 3 训练集（伪造算法识别） | 没有 |
| [aidatatang](data-versions.md#aidatatang) | zh | 语音识别、热词增强语音识别 | 145.5 | 中文手机朗读（aidatatang）；含清洗和热词版 | 快照 20260914、`备份桶:audio-data-contract/datasets/aidatatang/`、`备份桶:audio-data-contract/datasets/aidatatang_hotwords/` |
| [aishell](data-versions.md#aishell) | zh | 语音识别、热词增强语音识别 | 179.0 | 中文朗读（AISHELL-1）；含清洗和热词版 | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/` 下 3 个目录 |
| [aishell2](data-versions.md#aishell2) | zh | 语音识别、热词增强语音识别 | ≈1,036.0 | 中文朗读（AISHELL-2）；含清洗和热词版 | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/` 下 3 个目录 |
| [aishell3](data-versions.md#aishell3) | zh | 语音识别、热词增强语音识别、语音合成 | 85.6 | 中文多人朗读（AISHELL-3）；含清洗、热词、TTS 版 | 部分版本：快照 20260914、`备份桶:audio-data-contract/` 下 3 个目录、`TTS 桶:AISHELL-3/`（原始数据） |
| [aishell4](data-versions.md#aishell4) | zh | 语音识别、diarization、带说话人标注的语音识别、说话人分段与归属、目标说话人语音识别 | 322.3 | 中文多人会议（AISHELL-4）；含轮流说话混合版 | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/aishell4/` |
| [aishell4_meeting_sot](data-versions.md#aishell4_meeting_sot) | zh | 带说话人标注的语音识别 | 377.5 | AISHELL-4 会议切窗的多人按人转写数据 | `备份桶:audio-data-contract/datasets/aishell4_meeting_sot/`、`备份桶:audio-data-contract/datasets/zh_farfield_channel_views/` |
| [aishell5_meeting_sot](data-versions.md#aishell5_meeting_sot) | zh | 带说话人标注的语音识别 | — | AISHELL-5 车内对话切窗的多人按人转写数据 | `备份桶:audio-data-contract/datasets/aishell5_meeting_sot/` |
| [aishellmix](data-versions.md#aishellmix) | zh | 目标说话人语音识别 | 7,489.2 | AISHELL-2 混合的目标说话人训练与测试数据 | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/aishellmix/` |
| [alimeeting](data-versions.md#alimeeting) | zh | 语音识别、连续语音分离、diarization、重叠语音检测、带说话人标注的语音识别、说话人分段与归属、目标说话人语音识别 | 427.7 | 中文远场会议，多人重叠语音（AliMeeting） | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/alimeeting/`、`备份桶:audio-data-contract/datasets/alimeeting_sdm/` |
| [alimeeting_near_farsim_meeting_sot](data-versions.md#alimeeting_near_farsim_meeting_sot) | zh | 带说话人标注的语音识别 | 399.5 | AliMeeting 近讲加混响噪声模拟远场的会议窗口 | `备份桶:audio-data-contract/datasets/alimeeting_near_farsim_meeting_sot/` |
| [alimeeting_sdm_meeting_sot](data-versions.md#alimeeting_sdm_meeting_sot) | zh | 带说话人标注的语音识别 | 327.3 | AliMeeting 远场会议切窗的多人按人转写数据 | `备份桶:audio-data-contract/datasets/alimeeting_sdm_meeting_sot/`、`备份桶:audio-data-contract/datasets/zh_farfield_channel_views/` |
| [biic_podcast_ser](data-versions.md#biic_podcast_ser) | zh | 语音情感识别 | 22.6 | 中文播客情感识别评测（BIIC-Podcast） | 快照 20260914、`备份桶:audio-data-contract/datasets/biic_podcast_ser/` |
| [business_feedback](data-versions.md#business_feedback) | zh | 目标说话人语音识别 | 0.1 | 业务反馈的目标说话人 bad case，仅评测 | `备份桶:audio-data-contract/datasets/business_feedback/` |
| [childmandarin](data-versions.md#childmandarin) | zh | 语音识别 | 41.0 | 3–5 岁儿童普通话语音（ChildMandarin） | 快照 20260914、`备份桶:audio-data-contract/datasets/childmandarin/` |
| [childtalk](data-versions.md#childtalk) | zh | 语音识别、带说话人标注的语音识别 | 125.4 | 多方言儿童与看护人对话（ChildTalk） | 没有 |
| [cicc_wealth](data-versions.md#cicc_wealth) | zh | 热词增强语音识别 | 3,553.7 | 中文金融热词合成语音，含清洗版及原稿 | 没有 |
| [cicc_wealth_eval](data-versions.md#cicc_wealth_eval) | zh | 热词增强语音识别 | 2.8 | 中文金融热词专项合成语音评测 | `备份桶:audio-data-contract/datasets/cicc_wealth_eval/` |
| [cnceleb1](data-versions.md#cnceleb1) | zh | 说话人身份识别、声纹验证 | 270.1 | 中文跨场景声纹数据（CN-Celeb1） | 快照 20260914、`备份桶:audio-data-contract/datasets/cnceleb1/` |
| [cnceleb2](data-versions.md#cnceleb2) | zh | 说话人身份识别、声纹验证 | 1,084.3 | 中文跨场景声纹训练数据（CN-Celeb2） | 快照 20260914、`备份桶:audio-data-contract/datasets/cnceleb2/` |
| [common_voice_zh](data-versions.md#common_voice_zh) | zh | 语音识别、热词增强语音识别 | 76.1 | Common Voice 中文众包朗读；含清洗、热词、加噪版 | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/` 下 25 个目录 |
| [common_voice_zh_hk](data-versions.md#common_voice_zh_hk) | yue | 语音识别 | 25.3 | 众包朗读粤语（Common Voice 香港） | 快照 20260914、`备份桶:audio-data-contract/datasets/common_voice_zh_hk/` |
| [context_correction_clean_zh](data-versions.md#context_correction_clean_zh) | zh | 语音识别、目标说话人语音识别 | — | 上下文纠偏 GRPO 奖励用的目标位置（第二轮配方） | `备份桶:audio-data-contract/datasets/context_correction_clean_zh/` |
| [context_correction_synth_zh](data-versions.md#context_correction_synth_zh) | zh | 语音识别、目标说话人语音识别 | 33.1 | 合成说字数据的 TTS 声音做的普通识别对话（所有人的话） | 部分版本：`备份桶:audio-data-contract/datasets/context_correction_synth_zh/` |
| [context_correction_zh](data-versions.md#context_correction_zh) | zh | 语音识别、目标说话人语音识别 | 40.5 | 中文上下文纠偏评测集，同音词按语境写 | `备份桶:audio-data-contract/datasets/context_correction_zh/` |
| [csemotions](data-versions.md#csemotions) | zh | 语音情感识别、语音合成 | 10.2 | 中文表演情绪语音（CSEMOTIONS） | 部分版本：`备份桶:audio-data-contract/DATA-TTS-UNIFIED/datasets/csemotions/`、`TTS 桶:CSEMOTIONS/`（原始数据） |
| [dingqiao_meeting](data-versions.md#dingqiao_meeting) | zh | 说话人分段与归属 | 0.3 | — | 快照 20260918 |
| [duplexconv](data-versions.md#duplexconv) | zh | 语音识别、带说话人标注的语音识别、说话人分段与归属 | 2,000.2 | 中文多人自然对话，LLM 辅助标注（DuplexConv） | 没有 |
| [emilia2_zh_dialogue_diarize](data-versions.md#emilia2_zh_dialogue_diarize) | zh | 语音识别、diarization、带说话人标注的语音识别 | 3,167.4 | Emilia2 中文对话的说话人日志伪标签 | 部分版本：`备份桶:audio-data-contract/datasets/emilia2_zh_dialogue_diarize/` |
| [emilia2_zh_overlap_farsim](data-versions.md#emilia2_zh_overlap_farsim) | zh | 带说话人标注的语音识别 | — | Emilia2 中文对话重排的重叠远场多人数据 | `备份桶:audio-data-contract/datasets/emilia2_zh_overlap_farsim/` |
| [emilia_nv](data-versions.md#emilia_nv) | zh | 语音识别、语音合成 | 573.4 | 普通话副语言语音（Emilia-NV） | 部分版本：`备份桶:audio-data-contract/DATA-TTS-UNIFIED/datasets/emilia_nv/` |
| [emilia_zh](data-versions.md#emilia_zh) | zh | 语音识别 | 40,848.4 | Emilia 中文野外语音（已清洗） | 快照 20260914、`备份桶:audio-data-contract/datasets/emilia_zh/` |
| [emotion1200_zh](data-versions.md#emotion1200_zh) | zh | 说话人情感分类、情感与说话风格描述、语音情感识别 | 4.9 | 中文情感识别与描述评测（Emotion1200） | 快照 20260914、`备份桶:audio-data-contract/datasets/` 下 3 个目录 |
| [fleurs_zh](data-versions.md#fleurs_zh) | zh | 语音识别 | 14.1 | 多语朗读中文部分（FLEURS） | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/fleurs_zh/` |
| [hi_mia](data-versions.md#hi_mia) | zh | 说话人身份识别、声纹验证 | 533.6 | 固定中文唤醒词的远场声纹验证（HI-MIA） | 快照 20260914、`备份桶:audio-data-contract/datasets/hi_mia/` |
| [hw_grpo_candidates](data-versions.md#hw_grpo_candidates) | zh | 热词增强语音识别 | 62.1 | GRPO 热词挖掘候选（未背过的中文热词提示，含近音易混词） | `备份桶:audio-data-contract/datasets/hw_grpo_candidates/` |
| [kespeech](data-versions.md#kespeech) | zh | 语音识别、热词增强语音识别 | 1,434.8 | 普通话与 8 种次方言（KeSpeech）；含清洗和热词版 | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/kespeech/`、`备份桶:audio-data-contract/datasets/kespeech_hotwords/` |
| [legco_speech](data-versions.md#legco_speech) | yue | 语音识别 | 20,227.2 | 香港立法会会议粤语 | 快照 20260914、`备份桶:audio-data-contract/datasets/legco_speech/` |
| [m3ed_ser](data-versions.md#m3ed_ser) | zh | 语音情感识别 | 1.7 | 中文电视剧对话情感识别评测（M3ED） | 快照 20260914、`备份桶:audio-data-contract/datasets/m3ed_ser/` |
| [magicdata](data-versions.md#magicdata) | zh | 语音识别、热词增强语音识别 | 754.7 | 中文手机朗读（MAGICDATA）；含清洗和热词版 | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/magicdata/`、`备份桶:audio-data-contract/datasets/magicdata_hotwords/` |
| [magicdata_dialect_tts_lite_cantonese](data-versions.md#magicdata_dialect_tts_lite_cantonese) | yue | 语音识别、语音合成 | 0.2 | 广州粤语 TTS 录音小样本（MagicData） | 没有 |
| [magicdata_dialect_tts_lite_henan](data-versions.md#magicdata_dialect_tts_lite_henan) | zh | 语音识别、语音合成 | 0.2 | 河南话 TTS 录音小样本（MagicData） | 没有 |
| [magicdata_dialect_tts_lite_northeastern](data-versions.md#magicdata_dialect_tts_lite_northeastern) | zh | 语音识别、语音合成 | 0.2 | 东北话 TTS 录音小样本（MagicData） | 没有 |
| [magicdata_dialect_tts_lite_sichuanese](data-versions.md#magicdata_dialect_tts_lite_sichuanese) | zh | 语音识别、语音合成 | 0.2 | 四川话 TTS 录音小样本（MagicData） | 没有 |
| [magicdata_dialect_tts_lite_wu](data-versions.md#magicdata_dialect_tts_lite_wu) | zh | 语音识别、语音合成 | 0.2 | 吴语 TTS 录音小样本（MagicData） | 没有 |
| [magicdata_multistream_zh](data-versions.md#magicdata_multistream_zh) | zh | 语音识别、带说话人标注的语音识别 | 5.2 | 中文双人自然对话分轨录音（MagicData 样本） | 没有 |
| [magicdata_ramc](data-versions.md#magicdata_ramc) | zh | 语音识别、diarization、带说话人标注的语音识别、说话人分段与归属、目标说话人语音识别 | 403.5 | 中文手机通话自然对话（MagicData-RAMC） | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/magicdata_ramc/` |
| [magicdata_ramc_farsim_meeting_sot](data-versions.md#magicdata_ramc_farsim_meeting_sot) | zh | 带说话人标注的语音识别 | 566.6 | RAMC 对话加混响噪声模拟远场的窗口 | `备份桶:audio-data-contract/datasets/magicdata_ramc_farsim_meeting_sot/` |
| [magicdata_ramc_meeting_sot](data-versions.md#magicdata_ramc_meeting_sot) | zh | 带说话人标注的语音识别 | — | MagicData-RAMC 对话切窗的按人转写数据 | `备份桶:audio-data-contract/datasets/magicdata_ramc_meeting_sot/` |
| [magichub_cantonese_conversation](data-versions.md#magichub_cantonese_conversation) | yue | 语音识别、带说话人标注的语音识别 | 4.4 | 广州粤语双人对话（MagicHub） | 没有 |
| [magichub_cantonese_read](data-versions.md#magichub_cantonese_read) | yue | 语音识别 | 4.1 | 广州粤语日常句子朗读（MagicHub） | 没有 |
| [magichub_cantonese_read_in_vehicle](data-versions.md#magichub_cantonese_read_in_vehicle) | yue | 语音识别 | 5.8 | 广州粤语车内指令朗读（MagicHub） | 没有 |
| [magichub_changsha_dialect_conversation](data-versions.md#magichub_changsha_dialect_conversation) | zh | 语音识别、带说话人标注的语音识别 | 2.1 | 长沙话双人对话分轨（MagicHub） | 没有 |
| [magichub_chuan_yu_dialect](data-versions.md#magichub_chuan_yu_dialect) | zh | 语音识别 | 38.5 | 川渝 12 城方言朗读（MagicHub） | 没有 |
| [magichub_nanchang_dialect_conversation](data-versions.md#magichub_nanchang_dialect_conversation) | zh | 语音识别、带说话人标注的语音识别 | 2.0 | 南昌话双人对话分轨（MagicHub） | 没有 |
| [magichub_shanghai_dialect_conversation](data-versions.md#magichub_shanghai_dialect_conversation) | zh | 语音识别、带说话人标注的语音识别 | 4.3 | 上海话双人对话（MagicHub） | 没有 |
| [magichub_shanghai_dialect_read](data-versions.md#magichub_shanghai_dialect_read) | zh | 语音识别 | 4.4 | 上海话日常句子朗读（MagicHub） | 没有 |
| [magichub_sichuan_dialect_conversation](data-versions.md#magichub_sichuan_dialect_conversation) | zh | 语音识别、带说话人标注的语音识别 | 4.9 | 四川话双人对话（MagicHub） | 没有 |
| [magichub_sichuan_dialect_read](data-versions.md#magichub_sichuan_dialect_read) | zh | 语音识别 | 7.1 | 四川话日常句子朗读（MagicHub） | 没有 |
| [magichub_singapore_mandarin_conversation](data-versions.md#magichub_singapore_mandarin_conversation) | zh | 语音识别、带说话人标注的语音识别 | 4.1 | 新加坡华语双人对话分轨（MagicHub） | 没有 |
| [magichub_tianjin_dialect_conversation](data-versions.md#magichub_tianjin_dialect_conversation) | zh | 语音识别、带说话人标注的语音识别 | 4.0 | 天津话双人对话分轨（MagicHub） | 没有 |
| [magichub_wu_accent_mandarin_conversation](data-versions.md#magichub_wu_accent_mandarin_conversation) | zh | 语音识别、带说话人标注的语音识别 | 1.5 | 吴语口音普通话对话分轨（MagicHub） | 没有 |
| [magichub_wuhan_dialect_read](data-versions.md#magichub_wuhan_dialect_read) | zh | 语音识别 | 5.1 | 武汉话日常句子朗读（MagicHub） | 没有 |
| [magichub_zh_conversation](data-versions.md#magichub_zh_conversation) | zh | 语音识别、带说话人标注的语音识别 | 4.0 | 普通话面对面对话（MagicHub） | 没有 |
| [magichub_zh_conversation_multidevice](data-versions.md#magichub_zh_conversation_multidevice) | zh | 语音识别、带说话人标注的语音识别 | 10.4 | 普通话话题对话六路多设备同录（MagicHub） | 没有 |
| [magichub_zh_emotional_read](data-versions.md#magichub_zh_emotional_read) | zh | 语音识别、语音情感识别、语音合成 | 1.7 | 普通话多人情感朗读（MagicHub） | 没有 |
| [magichub_zh_heavy_accent_conversation](data-versions.md#magichub_zh_heavy_accent_conversation) | zh | 语音识别、带说话人标注的语音识别 | 43.9 | 重口音普通话双人对话分轨（MagicHub） | 没有 |
| [magichub_zh_interview_conversation](data-versions.md#magichub_zh_interview_conversation) | zh | 语音识别、带说话人标注的语音识别 | 8.3 | 普通话访谈与自媒体口播（MagicHub） | 没有 |
| [magichub_zh_read_in_vehicle](data-versions.md#magichub_zh_read_in_vehicle) | zh | 语音识别 | 6.2 | 普通话车内指令朗读双麦（MagicHub） | 没有 |
| [magichub_zh_read_in_vehicle_2](data-versions.md#magichub_zh_read_in_vehicle_2) | zh | 语音识别 | 8.5 | 普通话车载场景句子朗读（MagicHub） | 没有 |
| [magichub_zh_read_keyword_spotting](data-versions.md#magichub_zh_read_keyword_spotting) | zh | 语音识别 | 3.2 | 普通话唤醒词三语速朗读（MagicHub） | 没有 |
| [magichub_zh_read_keyword_spotting_2](data-versions.md#magichub_zh_read_keyword_spotting_2) | zh | 语音识别 | 6.8 | 普通话唤醒词三语速朗读二（MagicHub） | 没有 |
| [magichub_zh_telephony_conversation](data-versions.md#magichub_zh_telephony_conversation) | zh | 语音识别、带说话人标注的语音识别 | 5.1 | 普通话话题电话对话 8 kHz（MagicHub） | 没有 |
| [magichub_zh_tts_customer_service](data-versions.md#magichub_zh_tts_customer_service) | zh | 语音识别、语音合成 | 0.4 | 普通话客服场景女声 TTS 录音（MagicHub） | 没有 |
| [magichub_zh_tts_daily_use](data-versions.md#magichub_zh_tts_daily_use) | zh | 语音识别、语音合成 | 2.3 | 普通话女声 TTS 录音电脑手机同录（MagicHub） | 没有 |
| [magichub_zh_web_meeting](data-versions.md#magichub_zh_web_meeting) | zh | 语音识别、带说话人标注的语音识别 | 5.2 | 普通话网络会议 8 kHz（MagicHub） | 没有 |
| [magichub_zhengzhou_dialect_conversation](data-versions.md#magichub_zhengzhou_dialect_conversation) | zh | 语音识别、带说话人标注的语音识别 | 2.0 | 郑州话双人对话分轨（MagicHub） | 没有 |
| [magichub_zhengzhou_dialect_read](data-versions.md#magichub_zhengzhou_dialect_read) | zh | 语音识别 | 5.0 | 郑州话日常句子朗读（MagicHub） | 没有 |
| [mdcc](data-versions.md#mdcc) | yue | 语音识别 | 73.6 | 香港粤语有声书朗读（MDCC）；含加噪版 | 快照 20260914、`备份桶:audio-data-contract/datasets/` 下 6 个目录 |
| [meeting_synth_zh](data-versions.md#meeting_synth_zh) | zh | 带说话人标注的语音识别 | — | 在线合成会议的模板与素材库 | 没有 |
| [mir1k](data-versions.md#mir1k) | zh | noise | 2.2 | 中文流行歌卡拉 OK 片段，人声伴奏分轨（MIR-1K） | `备份桶:audio-data-contract/datasets/mir1k/` |
| [police_asr_unified](data-versions.md#police_asr_unified) | zh | 语音识别 | 805.6 | 警务合成语音统合版（V1–V6 合并） | 部分版本：快照 20260914、快照 20260921、`备份桶:audio-data-contract/datasets/` 下 7 个目录 |
| [police_number_reading_train](data-versions.md#police_number_reading_train) | zh | 热词增强语音识别 | 44.6 | 警务号码报读训练数据（手机号、身份证），每条配无关警务热词 | 没有 |
| [police_robust_monitor](data-versions.md#police_robust_monitor) | zh | 语音识别 | — | 警务合成测试语音的干净及 7 种退化版本，只用于评测 | `备份桶:audio-data-contract/datasets/police_robust_monitor/` |
| [police_scene_bench](data-versions.md#police_scene_bench) | zh | 语音识别、热词增强语音识别、带说话人标注的语音识别、目标说话人语音识别 | 70.7 | 鼎桥验收表各使用场景的模拟评测，仅评测 | `备份桶:audio-data-contract/datasets/police_scene_bench/` |
| [police_terms_single](data-versions.md#police_terms_single) | zh | 语音识别 | 1.7 | 警务术语单说测试集，仅评测 | `备份桶:audio-data-contract/datasets/police_terms_single/` |
| [police_terms_single_train](data-versions.md#police_terms_single_train) | zh | 语音识别、热词增强语音识别 | 11.7 | 警务术语单说训练集 | 部分版本：`备份桶:audio-data-contract/datasets/police_terms_single_train/` |
| [police_text_gaps_train](data-versions.md#police_text_gaps_train) | zh | 语音识别 | 29.6 | 警务训练文本缺口的按类别补量（13 个说法） | 部分版本：`备份桶:audio-data-contract/datasets/police_text_gaps_train/` |
| [police_v6_test_instr_train](data-versions.md#police_v6_test_instr_train) | zh | 语音识别 | 18.1 | V6 留在测试集的 5 条指令的训练语音 | 部分版本：`备份桶:audio-data-contract/datasets/police_v6_test_instr_train/` |
| [primewords](data-versions.md#primewords) | zh | 语音识别 | 99.0 | 中文手机朗读（Primewords）；含清洗版 | 快照 20260914、`备份桶:audio-data-contract/datasets/primewords/` |
| [realman](data-versions.md#realman) | zh | 语音识别、noise、sound_source_localization、speech_enhancement | 83.7 | 真实录制的中文多通道阵列语音（RealMAN） | 快照 20260914、`备份桶:audio-data-contract/datasets/realman/` |
| [realman_zh_far_asr](data-versions.md#realman_zh_far_asr) | zh | 语音识别 | 64.0 | RealMAN 远场中文转写训练数据 | `备份桶:audio-data-contract/datasets/zh_far_replay/` |
| [seniortalk](data-versions.md#seniortalk) | zh | 语音识别、带说话人标注的语音识别、说话人分段与归属 | 55.5 | 75–85 岁老人普通话对话（SeniorTalk） | 没有 |
| [shalcas22a](data-versions.md#shalcas22a) | zh | 语音识别、声纹验证 | 20.0 | 普通话高保真朗读口令短词长句（SHALCAS22A） | 没有 |
| [smiip_nv](data-versions.md#smiip_nv) | zh | 语音识别、语音合成 | 33.1 | 普通话表演副语言与情绪（SMIIP-NV） | 部分版本：`备份桶:audio-data-contract/DATA-TTS-UNIFIED/datasets/smiip_nv/` |
| [smoothconv](data-versions.md#smoothconv) | zh | 语音识别、语音情感识别、带说话人标注的语音识别、说话人分段与归属 | 100.5 | 中文多人自然对话，多声道人工精标（SmoothConv） | 没有 |
| [speechio](data-versions.md#speechio) | zh | 语音识别 | 63.8 | SpeechIO 中文 ASR 排行榜评测集 | 快照 20260914、`备份桶:audio-data-contract/datasets/speechio/` |
| [tal100_zh](data-versions.md#tal100_zh) | zh | 语音识别 | 5.5 | TAL 中文语音识别数据 | 快照 20260914、`备份桶:audio-data-contract/datasets/tal100_zh/` |
| [tdtech_badcase](data-versions.md#tdtech_badcase) | zh | 热词增强语音识别、目标说话人语音识别 | 0.5 | 鼎桥反馈的识别回退样本（e警保 × 多种热词表），仅评测 | `备份桶:audio-data-contract/datasets/tdtech_badcase/` |
| [tdtech_customer_bench](data-versions.md#tdtech_customer_bench) | zh | 语音识别、热词增强语音识别、目标说话人语音识别 | 0.1 | 鼎桥客户真实录音的语音识别评测，仅评测 | `备份桶:audio-data-contract/datasets/tdtech_customer_bench/` |
| [thchs30](data-versions.md#thchs30) | zh | 语音识别、热词增强语音识别 | ≈35.0 | 清华中文朗读（THCHS-30）；含热词版 | 快照 20260914、`备份桶:audio-data-contract/datasets/thchs30/`、`备份桶:audio-data-contract/datasets/thchs30_hotwords/` |
| [threed_speaker_zh_far_asr](data-versions.md#threed_speaker_zh_far_asr) | zh | 语音识别 | 75.5 | 3D-Speaker 远场普通话转写训练数据 | 部分版本：`备份桶:audio-data-contract/datasets/threed_speaker_zh_far_asr/`、`备份桶:audio-data-contract/datasets/zh_far_replay/` |
| [ts004](data-versions.md#ts004) | zh | 语音合成 | 1.4 | — | 没有 |
| [ts_asr_dev](data-versions.md#ts_asr_dev) | zh | 目标说话人语音识别 | 10.7 | 合成的中文目标说话人 ASR 开发集 | `备份桶:audio-data-contract/datasets/ts_asr_dev/` |
| [ts_asr_enroll_len](data-versions.md#ts_asr_enroll_len) | zh | 目标说话人语音识别 | 1.5 | 目标说话人评测：注册音频长度 | `备份桶:audio-data-contract/datasets/ts_asr_enroll_len/` |
| [ts_asr_nearfar](data-versions.md#ts_asr_nearfar) | zh | 目标说话人语音识别 | 115.0 | 目标说话人评测：同一窗口换注册换人（成对） | `备份桶:audio-data-contract/datasets/ts_asr_nearfar/` |
| [ts_asr_playback](data-versions.md#ts_asr_playback) | zh | 目标说话人语音识别 | 3.4 | 目标说话人评测：外放播放的干扰声 | `备份桶:audio-data-contract/datasets/ts_asr_playback/` |
| [tsasr_cross_speaker_diag](data-versions.md#tsasr_cross_speaker_diag) | zh | 目标说话人语音识别 | — | 目标说话人识别串人诊断集 | 没有 |
| [vcb_bench](data-versions.md#vcb_bench) | zh | spoken_qa | 1.5 | VCB-Bench 常识题：中文真人事实问答 | 没有 |
| [vitw_zh_far_asr](data-versions.md#vitw_zh_far_asr) | zh | 语音识别 | 49.6 | VITW 中文远场转写训练数据 | `备份桶:audio-data-contract/datasets/zh_far_replay/` |
| [wenetspeech](data-versions.md#wenetspeech) | zh | 语音识别、热词增强语音识别 | 10,025.4 | 中文网络语音万余小时（WenetSpeech）；含清洗版 | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/wenetspeech/`、`备份桶:audio-data-contract/datasets/wenetspeech_clean/` |
| [wenetspeech4tts](data-versions.md#wenetspeech4tts) | zh | 语音识别、语音合成 | ≈7,700.0 | WenetSpeech 筛出的中文 TTS 语音 | 快照 20260914、`备份桶:audio-data-contract/DATA-TTS-UNIFIED/datasets/wenetspeech4tts/`、`TTS 桶:WenetSpeech4TTS/`（原始数据） |
| [wenetspeech_chuan](data-versions.md#wenetspeech_chuan) | zh | 语音识别 | 10,259.6 | 川渝方言网络语音（WenetSpeech-Chuan） | 快照 20260914、`备份桶:audio-data-contract/datasets/wenetspeech_chuan/`、`备份桶:audio-data-contract/datasets/wenetspeech_dialects/` |
| [wenetspeech_diarize](data-versions.md#wenetspeech_diarize) | zh | diarization、带说话人标注的语音识别 | — | WenetSpeech 长音频的说话人日志伪标签 | 部分版本：`备份桶:audio-data-contract/datasets/wenetspeech_diarize/` |
| [wenetspeech_disfluency](data-versions.md#wenetspeech_disfluency) | zh | 语音识别 | 182.5 | WenetSpeech L 保留口语不流利词的转写 | 快照 20260914、`备份桶:audio-data-contract/datasets/wenetspeech/`、`备份桶:audio-data-contract/datasets/wenetspeech_disfluency/` |
| [wenetspeech_podcast](data-versions.md#wenetspeech_podcast) | zh | 语音识别 | 3,892.3 | WenetSpeech L 中的播客部分 | `备份桶:audio-data-contract/datasets/wenetspeech_podcast/` |
| [wenetspeech_wu](data-versions.md#wenetspeech_wu) | zh | 语音识别 | 8,740.7 | 吴语网络语音（WenetSpeech-Wu） | 快照 20260914、`备份桶:audio-data-contract/datasets/wenetspeech_dialects/`、`备份桶:audio-data-contract/datasets/wenetspeech_wu/` |
| [wenetspeech_wu_bench](data-versions.md#wenetspeech_wu_bench) | zh | 语音识别、语音翻译、语音情感识别、语音合成 | 9.8 | 吴语多任务评测集（WenetSpeech-Wu-Bench） | 没有 |
| [wenetspeech_youtube](data-versions.md#wenetspeech_youtube) | zh | 语音识别 | 6,113.1 | WenetSpeech L 中的 YouTube 部分 | `备份桶:audio-data-contract/datasets/wenetspeech_youtube/` |
| [wenetspeech_yue_all](data-versions.md#wenetspeech_yue_all) | yue | 语音识别 | 17,373.9 | 粤语网络语音（WenetSpeech-Yue）；含清洗版 | 快照 20260914、`备份桶:audio-data-contract/DATA-TTS/WenetSpeech-Yue/data/manifests/`、`备份桶:audio-data-contract/datasets/wenetspeech_yue/` |
| [wildelder](data-versions.md#wildelder) | zh | 语音识别 | 33.7 | 真实场景中文老年人语音（WildElder） | 没有 |
| [zh_first_char_quiet](data-versions.md#zh_first_char_quiet) | zh | 语音识别 | 23.9 | 首词偏轻、后接停顿的中文识别评测集 | 没有 |

## 混合语言及多语数据

| 数据集 | 语言 | 任务 | 时长（小时） | 简介 | COS |
|---|---|---|---:|---|---|
| [BAAI/CS-Dialogue long_wav (ModelScope master)](data-versions.md#baaics-dialogue-long_wav-modelscope-master) | en、zh、zh-en | 语音识别、带说话人标注的语音识别 | 98.3 | 中英语码转换双人对话（CS-Dialogue） | 快照 20260914、`备份桶:audio-data-contract/datasets/cs_dialogue/` |
| [ami](data-versions.md#ami) | en、zh | 语音识别、说话人分段与归属、目标说话人语音识别 | 259.3 | 英文会议远场版（AMI SDM）；含轮流说话混合版 | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/ami_sdm/` |
| [ascend](data-versions.md#ascend) | en、zh | 语音识别、语码转换语音识别 | 10.6 | 香港中英混说自然对话（ASCEND） | 部分版本：`备份桶:audio-data-contract/datasets/ascend/` |
| [asr_1205_qc](data-versions.md#asr_1205_qc) | ar、en、es、zh | 语音识别 | — | — | 没有 |
| [asr_babble_bench](data-versions.md#asr_babble_bench) | ar、en、es、id、ja、ko、pt、ru、th、zh | 语音识别 | 10.1 | 普通 ASR 背景人声评测集（中英），仅评测 | `备份桶:audio-data-contract/datasets/asr_babble_bench/` |
| [asr_babble_speech_pool](data-versions.md#asr_babble_speech_pool) | ar、en、es、id、ja、ko、pt、ru、th、zh | 语音识别 | 85.5 | 带房间背景人声的中英 ASR 训练句 | 部分版本：`备份桶:audio-data-contract/datasets/asr_babble_speech_pool/` |
| [asr_distant_talk_pool](data-versions.md#asr_distant_talk_pool) | en、zh | 语音识别 | 55.2 | 远处背景人声训练池：S2 正例划分 | 部分版本：`备份桶:audio-data-contract/datasets/asr_distant_talk_pool/` |
| [babble_noise_synth](data-versions.md#babble_noise_synth) | en、zh | noise | 50.0 | 合成中英背景人声噪声（5–20 人叠加） | `备份桶:audio-data-contract/datasets/noise_open/` |
| [babble_noise_train](data-versions.md#babble_noise_train) | ar、en、es、id、ja、ko、pt、ru、th、zh | noise | 50.0 | 训练用合成背景人声噪声（中英） | 部分版本：`备份桶:audio-data-contract/datasets/babble_noise_train/` |
| [basque_parliament](data-versions.md#basque_parliament) | es、eu | 语音识别、语码转换语音识别 | 1,462.3 | 巴斯克议会全会西语/巴斯克语发言 | 没有 |
| [ce_selection](data-versions.md#ce_selection) | ja、th | 语音识别、目标说话人语音识别 | — | — | 没有 |
| [codecfake_ucas](data-versions.md#codecfake_ucas) | en、zh | deepfake_detection | 706.5 | CodecFake 中英文编解码器重合成训练集 | 没有 |
| [cs_dialogue_meeting_sot](data-versions.md#cs_dialogue_meeting_sot) | zh、zh-en | 带说话人标注的语音识别 | — | CS-Dialogue 中英对话切窗的按人转写数据 | `备份桶:audio-data-contract/datasets/cs_dialogue_meeting_sot/` |
| [cs_dialogue_mix](data-versions.md#cs_dialogue_mix) | en、zh | 语音识别 | 31.0 | CS-Dialogue 对话中的中英混说语句 | 快照 20260914、`备份桶:audio-data-contract/datasets/cs_dialogue_mix/` |
| [cumix2017](data-versions.md#cumix2017) | en、yue | 语音识别 | 10.9 | 粤英语码转换语音（CUMIX2017） | 快照 20260914、`备份桶:audio-data-contract/datasets/cumix2017/` |
| [duplex_causal](data-versions.md#duplex_causal) | en、zh | full_duplex_dialogue | 4.0 | 中英真人判停、不流畅与模拟旁人干扰 | 没有 |
| [duplex_multitool](data-versions.md#duplex_multitool) | en、zh | full_duplex_dialogue | 64.0 | 中英六域双轨工具对话与因果判停切点 | 没有 |
| [educs](data-versions.md#educs) | en、zh | 语音识别、语码转换语音识别 | 1,456.7 | 网络英语教学课中英混说讲解（EduCS） | 没有 |
| [emilia](data-versions.md#emilia) | de、en、fr、ja、ko、zh | 语音识别、语音合成 | 101,655.6 | 日语普通识别训练 v1（清洗 + 热词） | 部分版本：`备份桶:audio-data-contract/DATA-TTS-UNIFIED/datasets/emilia/`、`备份桶:audio-data-contract/datasets/emilia/`、`TTS 桶:Emilia/`（原始数据） |
| [emilia2](data-versions.md#emilia2) | ar、as、bn、cs、da、de、el、en、es、fa、fi、fil、fr、gu、hi、hu、it、ja、kn、ko、mk、ml、mr、ne、nl、pa、pl、pt、ro、ru、sa、sd、sv、ta、te、th、tr、ur、vi、yue、zh | 语音识别、语码转换语音识别、diarization、语音合成 | 146,325.0 | 多语种视频野外语音（Emilia2）；含中英解包版 | 部分版本：`备份桶:audio-data-contract/` 下 3 个目录、`TTS 桶:Emilia2/`（原始数据） |
| [emilia2_dialog](data-versions.md#emilia2_dialog) | en、zh | 目标说话人语音识别 | 15,031.0 | Emilia2 中英对话的轮流说话目标说话人数据 | 部分版本：`备份桶:audio-data-contract/datasets/emilia2_dialog/` |
| [emilia2_mix](data-versions.md#emilia2_mix) | en、zh | 目标说话人语音识别 | 35,744.6 | Emilia2 长音频合成的 2/3 人目标说话人混合 | 部分版本：`备份桶:audio-data-contract/datasets/emilia2-mix/`、`备份桶:audio-data-contract/datasets/emilia2_mix/` |
| [emilia2_short](data-versions.md#emilia2_short) | en、zh | 语音识别 | 5,102.9 | A 线英文合成对话（Emilia2 短句拼接） | 部分版本：`备份桶:audio-data-contract/datasets/emilia2_short/` |
| [emilia_yodas](data-versions.md#emilia_yodas) | de、en、fr、ja、ko、zh | 语音识别、语音合成 | 113,820.6 | 日语普通识别训练 v1（清洗 + 热词） | 部分版本：`TTS 桶:Emilia-YODAS/`（原始数据） |
| [emiliaduplex](data-versions.md#emiliaduplex) | de、en、es、fr、it、ja、ko、pt、ru、zh | full_duplex_dialogue | 64,946.8 | EmiliaDuplex 合成全双工对话双声道完整版 | 没有 |
| [emiliaduplex_compact](data-versions.md#emiliaduplex_compact) | de、en、es、fr、it、ja、ko、pt、ru、zh | full_duplex_dialogue | 64,784.2 | 合成全双工对话用户音轨（EmiliaDuplex） | 没有 |
| [eval_overlap](data-versions.md#eval_overlap) | ar、en、es、ja、pt、zh | 语音识别 | — | 评测隔离名单（标出不删）：英文榜单 | 没有 |
| [farfield_speech_noise_1spk](data-versions.md#farfield_speech_noise_1spk) | en、zh | noise | 32.7 | 1–3 人远场人声噪声（Emilia 干声加混响） | `备份桶:audio-data-contract/datasets/` 下 3 个目录 |
| [financial_voice_archive](data-versions.md#financial_voice_archive) | ar、en、hi、ja、ko、ru、th、und、zh | 语音识别 | 4,029.1 | 英语为主的多语种财报电话会和投资者活动短音频，配机器转写 | 没有 |
| [flexivoice](data-versions.md#flexivoice) | en、ja、ko、zh | 语音合成 | 9,752.2 | — | `备份桶:audio-data-contract/DATA-TTS-UNIFIED/datasets/flexivoice/` |
| [genshin_voice](data-versions.md#genshin_voice) | en-US、ja、ko、zh | 语音合成 | 1,039.7 | 《原神》多语配音，TTS 用 | `备份桶:audio-data-contract/DATA-TTS-UNIFIED/datasets/genshin_voice/`、`TTS 桶:genshin-voice/`（原始数据） |
| [gigaspeech_bench](data-versions.md#gigaspeech_bench) | ar、en、fil、id、ja、ko、ms、th、vi、yue、zh | 语音识别、语音翻译、带说话人标注的语音识别、说话人分段与归属 | 903.6 | 多方言多语种 ASR 评测（GigaSpeechBench） | 没有 |
| [hard_hw_sft](data-versions.md#hard_hw_sft) | en、zh | 热词增强语音识别 | 109.4 | 热词难例 SFT 数据（ShareGPT 格式） | 部分版本：`备份桶:audio-data-contract/datasets/hard_hw_sft/` |
| [hotword_bench](data-versions.md#hotword_bench) | ar、en、es、id、ja、ko、pt、ru、th、zh | 热词增强语音识别 | — | 中英热词评测集，仅评测 | 部分版本：`备份桶:audio-data-contract/datasets/hotword_bench/` |
| [hotword_bench_negative](data-versions.md#hotword_bench_negative) | ar、es、id、ja、ko、pt、ru、th | 热词增强语音识别 | 4.6 | 八语种热词负例，机器空标注，固定干扰词，仅供评测 | `备份桶:audio-data-contract/datasets/hotword_bench_negative/` |
| [hungyi_lee_lectures](data-versions.md#hungyi_lee_lectures) | en、zh | 语音识别、语码转换语音识别 | 16.9 | 李宏毅 2025–2026 课程中英混说讲课 | 没有 |
| [hw_sft](data-versions.md#hw_sft) | en、zh | 语音识别、热词增强语音识别 | 2,636.5 | 热词 SFT 数据（ShareGPT 格式），含普通转写 | 部分版本：`备份桶:audio-data-contract/datasets/hw_sft/` |
| [indicvoices](data-versions.md#indicvoices) | as、bn、brx、doi、gu、hi、kn、kok、ks、mai、ml、mni、mr、ne、or、pa、sa、sat、sd、ta、te、ur | 语音识别 | — | 22 种印度语言自然语音（IndicVoices） | 快照 20260914 |
| [lookalike_table](data-versions.md#lookalike_table) | en、zh | 目标说话人语音识别 | — | TS 在线混合用的相近说话人查表 | 没有 |
| [magichub_zh_en_codemix_conversation](data-versions.md#magichub_zh_en_codemix_conversation) | en、zh | 语音识别、语码转换语音识别、带说话人标注的语音识别 | 11.5 | 中英混说双人自然对话分轨（MagicHub） | 没有 |
| [mediaspeech](data-versions.md#mediaspeech) | ar、es | 语音识别 | 20.0 | 阿/西语 YouTube 媒体语音评测集 | 没有 |
| [meeting_benchmark](data-versions.md#meeting_benchmark) | en、zh、zh-en | 带说话人标注的语音识别 | 21.2 | 约 180 秒长度的中英会议转写评测集 | `备份桶:audio-data-contract/datasets/meeting_180s_benchmark/` |
| [meeting_selection_panel](data-versions.md#meeting_selection_panel) | en、zh | 带说话人标注的语音识别 | 12.4 | 会议模型选模面板（中英真实会议） | `备份桶:audio-data-contract/datasets/meeting_selection_panel/` |
| [meli](data-versions.md#meli) | en、zh | 语音识别 | 42.5 | 普英双语者访谈与朗读（MELI） | 没有 |
| [mls_sidon](data-versions.md#mls_sidon) | de、en、es、fr、it、nl、pl、pt | 语音识别、语音合成 | 50,834.3 | 8 种语言有声书，音频经 Sidon 修复（MLS） | `备份桶:audio-data-contract/DATA-TTS-UNIFIED/datasets/mls_sidon/` |
| [mtedx](data-versions.md#mtedx) | es、pt | 语音识别、热词增强语音识别 | 334.1 | TEDx 西语/葡语演讲（mTEDx，非商用） | 部分版本：`备份桶:audio-data-contract/datasets/mtedx/` |
| [multi-talker-sd](data-versions.md#multi-talker-sd) | en、zh | 语音识别、语码转换语音识别、连续语音分离、重叠语音检测、带说话人标注的语音识别、说话人分段与归属 | — | AISHELL-1、LibriSpeech 合成的多人对话 | 快照 20260914 |
| [multilingual_asr_bench](data-versions.md#multilingual_asr_bench) | ar、de、en、es、fr、hi、id、ja、ko、pt、ru、zh | 语音识别 | — | 十二种语言公开 ASR 测试集（只用于评测） | `备份桶:audio-data-contract/datasets/multilingual_asr_bench/` |
| [nonverbalspeech38k](data-versions.md#nonverbalspeech38k) | en、zh | 语音合成 | 130.6 | — | `备份桶:audio-data-contract/DATA-TTS-UNIFIED/datasets/nonverbalspeech38k/` |
| [ntuml2021](data-versions.md#ntuml2021) | en、zh | 语音识别、语码转换语音识别、speech_translation | 21.5 | 台大机器学习课中英混说讲课（ML2021） | 部分版本：`备份桶:audio-data-contract/datasets/ntuml2021/` |
| [open_asr_leaderboard](data-versions.md#open_asr_leaderboard) | de、en、es、fr、it、nl、pt、zh | 语音识别 | — | Open ASR 榜公开测试集的 HF 快照 | 部分版本：`备份桶:audio-data-contract/datasets/open_asr_leaderboard/` |
| [opendatalab_multilingual](data-versions.md#opendatalab_multilingual) | ar、cs、hu、ko、ru、sr、th、vi | 语音识别、热词增强语音识别 | 8,588.2 | 8 个语种的语音识别数据（OpenDataLab） | 部分版本：`备份桶:audio-data-contract/datasets/opendatalab_multilingual/`、`备份桶:computer-2/audio/`（原始数据）、`备份桶:opendatalab-multilingual/`（原始数据） |
| [opendialog](data-versions.md#opendialog) | en、zh | 语音识别、带说话人标注的语音识别、说话人分段与归属 | 6,832.5 | 网络真实音频中挖出的中英双人对话（OpenDialog） | 没有 |
| [real_t](data-versions.md#real_t) | en、zh | 目标说话人语音识别 | 11.3 | 真实会议目标说话人提取评测（REAL-T） | 没有 |
| [replaydf](data-versions.md#replaydf) | de、en、es、fr、it、pl | deepfake_detection | 133.8 | ReplayDF 扬声器重放录音（伪造检测） | 没有 |
| [retention_replay](data-versions.md#retention_replay) | ar、de、fr、it、ja、ko、nl、pt、ru | 语音识别 | — | 原版 Qwen3-ASR 标注的多语种保持数据 | `备份桶:audio-data-contract/datasets/retention_replay/` |
| [sot_many_speaker_word_zh_en](data-versions.md#sot_many_speaker_word_zh_en) | en、zh | 带说话人标注的语音识别 | 2,128.0 | — | `备份桶:audio-data-contract/datasets/sot_many_speaker_word_zh_en/` |
| [sot_multispeaker_zh_en](data-versions.md#sot_multispeaker_zh_en) | en、zh、zh-en | 带说话人标注的语音识别 | 7,664.4 | 1–5 人中英合成混音，按人完整转写 | 没有 |
| [speech_deepfake_bench](data-versions.md#speech_deepfake_bench) | ar、de、en、es、ro、ru、zh | deepfake_detection | 3,463.7 | 伪造语音检测评测集（SpoofRadar、DF-Arena） | `备份桶:audio-data-contract/datasets/speech_deepfake_bench/` |
| [speechfake](data-versions.md#speechfake) | en、es、et、fa、fi、fr、gl、he、hi、hu、id、is、it、ja、ka、ko、lv、zh | deepfake_detection | 1,098.0 | SpeechFake 双语伪造训练集（BD 部分） | 没有 |
| [starrail_voice](data-versions.md#starrail_voice) | en、ja、ko、zh-CN | 语音合成 | 692.6 | 《崩坏：星穹铁道》多语配音，TTS 用 | `备份桶:audio-data-contract/DATA-TTS-UNIFIED/datasets/starrail_voice/`、`TTS 桶:starrail-voice/`（原始数据） |
| [talcs](data-versions.md#talcs) | en、zh | 语音识别、热词增强语音识别 | 587.6 | 中英语码转换课堂语音（TALCS）；含热词和加噪版 | 快照 20260914、`备份桶:audio-data-contract/datasets/` 下 7 个目录 |
| [task43_train_exclusions](data-versions.md#task43_train_exclusions) | ar、en、und、zh | 语音识别、noise、目标说话人语音识别 | — | — | 没有 |
| [ts_asr_benchmark](data-versions.md#ts_asr_benchmark) | ar、en、es、id、ja、ko、pt、ru、th、zh | 目标说话人语音识别 | 46.5 | 合成的中文目标说话人 ASR 评测集 | `备份桶:audio-data-contract/datasets/ts_asr_benchmark/` |
| [ts_asr_crosslingual](data-versions.md#ts_asr_crosslingual) | ar、en、es、id、ja、ko、pt、ru、th、zh | 目标说话人语音识别 | 6.2 | — | `备份桶:audio-data-contract/datasets/ts_asr_crosslingual/` |
| [ts_asr_farfield](data-versions.md#ts_asr_farfield) | ar、en、es、id、ja、ko、pt、ru、th、zh | 目标说话人语音识别 | 5.2 | 目标说话人评测：远场与混响 | `备份桶:audio-data-contract/datasets/ts_asr_farfield/` |
| [ts_asr_handover](data-versions.md#ts_asr_handover) | ar、en、es、id、ja、ko、pt、ru、th、zh | 目标说话人语音识别 | 3.8 | 目标说话人评测：与他人交替说话 | `备份桶:audio-data-contract/datasets/ts_asr_handover/` |
| [ts_asr_hotwords](data-versions.md#ts_asr_hotwords) | ar、en、es、id、ja、ko、pt、ru、th、zh | 目标说话人语音识别 | — | — | 部分版本：`备份桶:audio-data-contract/datasets/ts_asr_hotwords/` |
| [ts_asr_nearshort](data-versions.md#ts_asr_nearshort) | en、zh | 目标说话人语音识别 | 2.5 | 目标说话人评测：他人只说一句约 1 秒短话 | `备份桶:audio-data-contract/datasets/ts_asr_nearshort/` |
| [ts_asr_noise](data-versions.md#ts_asr_noise) | ar、en、es、id、ja、ko、pt、ru、th、zh | 目标说话人语音识别 | 5.9 | 目标说话人评测：噪声与背景人声 | `备份桶:audio-data-contract/datasets/ts_asr_noise/` |
| [ts_asr_real](data-versions.md#ts_asr_real) | en、zh | 语音识别、目标说话人语音识别 | 96.5 | 真实会议对话的目标说话人评测集 | 部分版本：`备份桶:audio-data-contract/datasets/ts_asr_real/` |
| [ts_asr_shortseg](data-versions.md#ts_asr_shortseg) | ar、en、es、id、ja、ko、pt、ru、th、zh | 目标说话人语音识别 | 0.8 | 目标说话人评测：他人说话的 1–6 秒短片段 | `备份桶:audio-data-contract/datasets/ts_asr_shortseg/` |
| [ts_asr_singing](data-versions.md#ts_asr_singing) | ar、en、es、id、ja、ko、pt、ru、th、zh | 目标说话人语音识别 | 0.3 | 目标说话人评测：歌声干扰 | `备份桶:audio-data-contract/datasets/ts_asr_singing/` |
| [ts_hw_test](data-versions.md#ts_hw_test) | en、zh | 目标说话人语音识别 | 7.7 | 目标说话人加热词评测（LibriSpeech 风格） | 快照 20260914 |
| [ts_interference_pool](data-versions.md#ts_interference_pool) | ar、en、es、id、ja、ko、pt、ru、th、zh | ts_asr_interference | 2,876.2 | 在线混合用的干扰人语音素材池 | 部分版本：`备份桶:audio-data-contract/datasets/ts_interference_pool/` |
| [ts_nonspeech_pool](data-versions.md#ts_nonspeech_pool) | ar、en、es、id、ja、ko、pt、ru、th、zh | 语音识别 | 82.5 | 非人声与背景人声的空输出训练片段 | 部分版本：`备份桶:audio-data-contract/datasets/ts_nonspeech_pool/` |
| [ts_real_train](data-versions.md#ts_real_train) | en、zh | 目标说话人语音识别 | 123.6 | 真实会议切出的目标说话人训练窗口 | 部分版本：`备份桶:audio-data-contract/datasets/ts_real_train/` |
| [ts_scene_pool](data-versions.md#ts_scene_pool) | ar、en、es、id、ja、ko、pt、ru、th、zh | 语音识别、目标说话人语音识别 | 513.8 | 目标说话人难例场景素材（相近声音、交接） | 部分版本：`备份桶:audio-data-contract/datasets/ts_scene_pool/` |
| [tse_benchmark](data-versions.md#tse_benchmark) | en、zh | 目标说话人提取 | 6.0 | TSE 评测集：5 类声学环境，合成部分带干净目标 | `备份桶:audio-data-contract/datasets/tse_benchmark/` |
| [tts_crosslingual_enroll](data-versions.md#tts_crosslingual_enroll) | en、zh | 目标说话人语音识别 | 10.9 | — | 部分版本：`备份桶:audio-data-contract/datasets/tts_crosslingual_enroll/` |
| [turn_taking_bench](data-versions.md#turn_taking_bench) | en、zh | turn_taking | 4.6 | 真人停顿和换手测试集（中英，全双工模型该不该开口） | 没有 |
| [verifier_calibration](data-versions.md#verifier_calibration) | ar、en、es、pt、zh | verifier-calibration | — | 核对模型校准集：已知答案的样本，测核对方判不判得准 | 部分版本：`备份桶:audio-data-contract/datasets/context_correction_zh/` |
| [vitw](data-versions.md#vitw) | en、zh | 语音识别 | 1,085.4 | 真实场景中英语音（VITW）；含回声、远场等评测 | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/` 下 18 个目录 |
| [wavefake](data-versions.md#wavefake) | en、ja | deepfake_detection | 181.1 | WaveFake 1.2.0 声码器伪造语音 | 没有 |
| [waxal-asr](data-versions.md#waxal-asr) | ach、aka、am、dag、dga、ee、ff、kpo、lg、ln、mas、mg、nyn、om、sid、sn、sog、ti、wal | 语音识别 | — | 19 种非洲语言语音（WAXAL） | 快照 20260914 |
| [worldspeech](data-versions.md#worldspeech) | en、zh | 语音识别 | 6,741.7 | 台湾立法院与英语国家议会语音（WorldSpeech） | 没有 |
| [wutheringwaves](data-versions.md#wutheringwaves) | en、ja、ko、zh | 语音合成 | 134.8 | 《鸣潮》多语配音，TTS 用 | `备份桶:audio-data-contract/DATA-TTS-UNIFIED/datasets/wutheringwaves/`、`TTS 桶:WutheringWaves-2.2/`（原始数据） |
| [yodas_granary_es_pt](data-versions.md#yodas_granary_es_pt) | es、pt | 语音识别、热词增强语音识别 | 3,658.5 | YouTube 西语/葡语人工字幕语音（YODAS） | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/yodas_granary_es_pt/` |
| [yodas_zh_codeswitch](data-versions.md#yodas_zh_codeswitch) | en、zh | 语音识别、语码转换语音识别 | 29.1 | YouTube 中英混说视频片段（YODAS 子集） | 部分版本：`备份桶:audio-data-contract/datasets/yodas_zh_codeswitch/` |
| [zenless_voice](data-versions.md#zenless_voice) | en、ja、ko、zh | 语音合成 | 554.4 | 《绝区零》多语配音，TTS 用 | `备份桶:audio-data-contract/DATA-TTS-UNIFIED/datasets/zenless_voice/`、`TTS 桶:zenless-voice/`（原始数据） |

## 其他语言数据

| 数据集 | 语言 | 任务 | 时长（小时） | 简介 | COS |
|---|---|---|---:|---|---|
| [aqqd_v3](data-versions.md#aqqd_v3) | ar | 语音识别 | 99.3 | AQQD V3 阿语朗读录音，含十种诵读风格 | 没有 |
| [audioset_road_traffic](data-versions.md#audioset_road_traffic) | und | noise | — | AudioSet 道路交通噪声 | 快照 20260914、`备份桶:audio-data-contract/datasets/audioset_road_traffic/` |
| [banspeech_bn](data-versions.md#banspeech_bn) | bn | 语音识别 | 6.5 | 孟加拉语语音识别数据（BanSpeech） | 快照 20260914、`备份桶:audio-data-contract/datasets/banspeech_bn/` |
| [casablanca](data-versions.md#casablanca) | ar | 语音识别 | — | Casablanca 八种阿拉伯语方言 | `备份桶:audio-data-contract/datasets/casablanca/` |
| [cbtts_bn](data-versions.md#cbtts_bn) | bn | 语音识别 | 20.1 | 孟加拉语语音识别数据（CBTTS） | 快照 20260914、`备份桶:audio-data-contract/datasets/cbtts_bn/` |
| [cetuc](data-versions.md#cetuc) | pt | 语音识别、热词增强语音识别 | 144.7 | 巴西葡语朗读，101 人各约 1,000 句（CETUC） | 没有 |
| [ciempiess](data-versions.md#ciempiess) | es | 语音识别 | 18.4 | 墨西哥西班牙语广播语音（CIEMPIESS LIGHT） | 快照 20260914、`备份桶:audio-data-contract/datasets/` 下 5 个目录 |
| [cml_tts_fr](data-versions.md#cml_tts_fr) | fr | 语音识别 | 316.0 | 法语有声书朗读（CML-TTS） | 快照 20260914、`备份桶:audio-data-contract/datasets/cml_tts_fr/` |
| [common_voice_ar](data-versions.md#common_voice_ar) | ar | 语音识别、热词增强语音识别 | 60.3 | CV 24.0 阿拉伯语 dev/test | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/common_voice_ar/` |
| [common_voice_bn](data-versions.md#common_voice_bn) | bn | 语音识别 | 67.4 | 众包朗读孟加拉语（Common Voice） | 快照 20260914、`备份桶:audio-data-contract/datasets/common_voice_bn/` |
| [common_voice_de](data-versions.md#common_voice_de) | de | 语音识别 | 1,034.8 | 众包朗读德语（Common Voice） | 快照 20260914、`备份桶:audio-data-contract/datasets/common_voice_de/` |
| [common_voice_es](data-versions.md#common_voice_es) | es | 语音识别、热词增强语音识别 | 1,355.5 | 众包朗读西班牙语（Common Voice） | 快照 20260914、`备份桶:audio-data-contract/datasets/common_voice_es/` |
| [common_voice_fr](data-versions.md#common_voice_fr) | fr | 语音识别 | 924.1 | 众包朗读法语（Common Voice） | 快照 20260914、`备份桶:audio-data-contract/datasets/common_voice_fr/` |
| [common_voice_hi](data-versions.md#common_voice_hi) | hi | 语音识别 | 7.6 | Common Voice 17 印地语朗读 | `备份桶:audio-data-contract/datasets/common_voice_hi/` |
| [common_voice_id](data-versions.md#common_voice_id) | id | 语音识别 | 8.0 | Common Voice 17 印尼语朗读 | 部分版本：`备份桶:audio-data-contract/datasets/common_voice_id/` |
| [common_voice_ja](data-versions.md#common_voice_ja) | ja | 语音识别 | 48.2 | CV 24.0 日语 dev/test | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/common_voice_ja/` |
| [common_voice_ko](data-versions.md#common_voice_ko) | ko | 语音识别 | 2.6 | CV 24.0 韩语 dev/test | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/common_voice_ko/` |
| [common_voice_pt](data-versions.md#common_voice_pt) | pt | 语音识别、热词增强语音识别 | 184.3 | Common Voice 17 葡语朗读 | 部分版本：`备份桶:audio-data-contract/datasets/common_voice_pt/` |
| [common_voice_ru](data-versions.md#common_voice_ru) | ru | 语音识别 | 69.9 | 众包朗读俄语（Common Voice） | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/common_voice_ru/` |
| [common_voice_th](data-versions.md#common_voice_th) | th | 语音识别 | 66.9 | Common Voice 17 泰语朗读 | 没有 |
| [coraa](data-versions.md#coraa) | pt | 语音识别、热词增强语音识别 | 290.5 | 巴西葡语多来源语音（CORAA v1.1） | 部分版本：`备份桶:audio-data-contract/datasets/coraa/` |
| [coraa_mupe](data-versions.md#coraa_mupe) | pt | 语音识别、热词增强语音识别 | 365.2 | 巴西葡语生活访谈（CORAA MUPE） | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/coraa_mupe/` |
| [coraa_nurc_sp](data-versions.md#coraa_nurc_sp) | pt | 语音识别、热词增强语音识别 | 239.3 | 圣保罗口音葡语自发语音（NURC-SP） | 部分版本：`备份桶:audio-data-contract/datasets/coraa_nurc_sp/` |
| [demand](data-versions.md#demand) | und | noise | 46.7 | 16 麦阵列录制的多环境噪声（DEMAND） | `备份桶:audio-data-contract/datasets/demand/` |
| [dns5_noise_rir](data-versions.md#dns5_noise_rir) | und | rir、speech_enhancement | — | DNS Challenge 5 官方噪声与冲激响应包 | `备份桶:audio-data-contract/datasets/dns5_noise_rir/` |
| [dns5_noise_train](data-versions.md#dns5_noise_train) | und | noise、rir | 252.6 | 训练用 DNS5 噪声与模拟房间响应 | `备份桶:audio-data-contract/datasets/dns5_noise_train/` |
| [emilia_ja](data-versions.md#emilia_ja) | ja | 语音识别 | 1,715.5 | Emilia 日语野外语音 | 快照 20260914、`备份桶:audio-data-contract/datasets/emilia_ja/` |
| [emilia_ko](data-versions.md#emilia_ko) | ko | 语音识别 | 217.2 | Emilia 韩语野外语音 | 快照 20260914、`备份桶:audio-data-contract/datasets/emilia_ko/` |
| [fleurs_ar](data-versions.md#fleurs_ar) | ar | 语音识别、热词增强语音识别 | 8.2 | FLEURS 阿拉伯语 test | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/fleurs_ar/` |
| [fleurs_bn](data-versions.md#fleurs_bn) | bn | 语音识别 | 15.6 | 多语朗读孟加拉语部分（FLEURS） | 快照 20260914、`备份桶:audio-data-contract/datasets/fleurs_bn/` |
| [fleurs_de](data-versions.md#fleurs_de) | de | 语音识别 | 13.4 | 多语朗读德语部分（FLEURS） | 快照 20260914、`备份桶:audio-data-contract/datasets/fleurs_de/` |
| [fleurs_es](data-versions.md#fleurs_es) | es | 语音识别 | 13.2 | 多语朗读西班牙语部分（FLEURS） | 快照 20260914、`备份桶:audio-data-contract/datasets/fleurs_es/` |
| [fleurs_fr](data-versions.md#fleurs_fr) | fr | 语音识别 | 13.1 | 多语朗读法语部分（FLEURS） | 快照 20260914、`备份桶:audio-data-contract/datasets/fleurs_fr/` |
| [fleurs_hi](data-versions.md#fleurs_hi) | hi | 语音识别 | 2.1 | FLEURS 印地语朗读 | `备份桶:audio-data-contract/datasets/fleurs_hi/` |
| [fleurs_id](data-versions.md#fleurs_id) | id | 语音识别 | 9.1 | FLEURS 印尼语朗读 | 部分版本：`备份桶:audio-data-contract/datasets/fleurs_id/` |
| [fleurs_ja](data-versions.md#fleurs_ja) | ja | 语音识别 | 10.7 | FLEURS 日语 test | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/fleurs_ja/` |
| [fleurs_ko](data-versions.md#fleurs_ko) | ko | 语音识别 | 10.1 | FLEURS 韩语 test | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/fleurs_ko/` |
| [fleurs_pt](data-versions.md#fleurs_pt) | pt | 语音识别、热词增强语音识别 | 14.7 | FLEURS 巴西葡语朗读 | 部分版本：`备份桶:audio-data-contract/datasets/fleurs_pt/` |
| [fleurs_ru](data-versions.md#fleurs_ru) | ru | 语音识别 | 11.6 | 多语朗读俄语部分（FLEURS） | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/fleurs_ru/` |
| [fleurs_th](data-versions.md#fleurs_th) | th | 语音识别 | 13.3 | FLEURS 泰语朗读 | 没有 |
| [fsd50k](data-versions.md#fsd50k) | und | noise、sound_event | 108.6 | 200 类声音事件（FSD50K）：单一主事件训练子集 | 部分版本：`备份桶:audio-data-contract/datasets/noise_open/` |
| [galgame](data-versions.md#galgame) | ja | 语音合成 | 10,173.7 | 日语视觉小说配音，TTS 用 | `备份桶:audio-data-contract/DATA-TTS-UNIFIED/datasets/galgame/`、`TTS 桶:Galgame-VisualNovel-Reupload/`（原始数据） |
| [gigaspeech2_id](data-versions.md#gigaspeech2_id) | id | 语音识别、热词增强语音识别 | 1,980.1 | GigaSpeech 2 印尼语 test | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/gigaspeech2_id/`、`备份桶:audio-data-contract/datasets/gigaspeech2_id_hotwords/` |
| [gigaspeech2_th](data-versions.md#gigaspeech2_th) | th | 语音识别 | 3,411.6 | GigaSpeech 2 泰语 dev/test | 没有 |
| [golos](data-versions.md#golos) | ru | 语音识别 | — | Golos 俄语 crowd/farfield test | 部分版本：`备份桶:audio-data-contract/datasets/golos/` |
| [google_latam](data-versions.md#google_latam) | es | 语音识别 | 38.0 | 拉美六国西语朗读（Google 众包） | 快照 20260914、`备份桶:audio-data-contract/datasets/google_latam/` |
| [heroico](data-versions.md#heroico) | es | 语音识别 | 14.9 | 墨西哥军校西语朗读与问答（Heroico） | `备份桶:audio-data-contract/datasets/heroico/` |
| [kathbath](data-versions.md#kathbath) | hi | 语音识别 | — | Kathbath 印地语手机朗读评测划分 | `备份桶:audio-data-contract/datasets/kathbath/` |
| [koreaspeech](data-versions.md#koreaspeech) | ko | 语音识别 | 3,828.3 | 韩语语音识别数据（KoreaSpeech） | 快照 20260914 |
| [librivox_spanish](data-versions.md#librivox_spanish) | es | 语音识别 | 73.0 | LibriVox 西语有声书 | `备份桶:audio-data-contract/datasets/librivox_spanish/` |
| [maghrebi_ar](data-versions.md#maghrebi_ar) | ar | 语音识别 | — | 马格里布三国阿语候选录音，构建中，未开放训练。 | 没有 |
| [magicdata_ja_conversation](data-versions.md#magicdata_ja_conversation) | ja | 语音识别、带说话人标注的语音识别 | 5.2 | 日语双人手机自然对话分轨（MagicData 样本） | 没有 |
| [magichub_ar_egyptian_conversation](data-versions.md#magichub_ar_egyptian_conversation) | ar | 语音识别、带说话人标注的语音识别 | 2.6 | 埃及阿语双人对话分轨（MagicHub） | 没有 |
| [magichub_ar_yemeni_conversation](data-versions.md#magichub_ar_yemeni_conversation) | ar | 语音识别、带说话人标注的语音识别 | 5.4 | 也门阿语双人对话分轨（MagicHub） | 没有 |
| [magichub_es_conversation](data-versions.md#magichub_es_conversation) | es | 语音识别、带说话人标注的语音识别 | 5.9 | 西班牙本土西语双人对话（MagicHub） | 没有 |
| [magichub_es_duplex_conversation](data-versions.md#magichub_es_duplex_conversation) | es | 语音识别、带说话人标注的语音识别 | 5.4 | 西语双工自然对话分轨（MagicHub） | 没有 |
| [magichub_es_latam_read](data-versions.md#magichub_es_latam_read) | es | 语音识别 | 4.1 | 拉美西语日常句子朗读（MagicHub） | 没有 |
| [magichub_id_conversation](data-versions.md#magichub_id_conversation) | id | 语音识别、带说话人标注的语音识别 | 2.5 | 印尼语双人对话分轨（MagicHub） | 没有 |
| [magichub_id_read](data-versions.md#magichub_id_read) | id | 语音识别 | 3.6 | 印尼语日常句子朗读（MagicHub） | 没有 |
| [magichub_ja_read](data-versions.md#magichub_ja_read) | ja | 语音识别 | 18.8 | 日语日常句子朗读（MagicHub） | 没有 |
| [magichub_ko_conversation](data-versions.md#magichub_ko_conversation) | ko | 语音识别 | 5.4 | 韩语双人手机话题对话（MagicHub ASR-KCSC） | 没有 |
| [magichub_ko_duplex_conversation](data-versions.md#magichub_ko_duplex_conversation) | ko | 语音识别、带说话人标注的语音识别 | 5.4 | 韩语双工自然对话分轨（MagicHub） | 没有 |
| [magichub_ko_read](data-versions.md#magichub_ko_read) | ko | 语音识别 | 3.9 | 韩语日常句子朗读（MagicHub） | 没有 |
| [magichub_pt_br_conversation](data-versions.md#magichub_pt_br_conversation) | pt | 语音识别、带说话人标注的语音识别 | 5.5 | 巴西葡语双人对话分轨（MagicHub） | 没有 |
| [magichub_ru_read](data-versions.md#magichub_ru_read) | ru | 语音识别 | 7.0 | 俄语日常句子朗读（MagicHub） | 没有 |
| [magichub_th_read](data-versions.md#magichub_th_read) | th | 语音识别 | 4.9 | 泰语日常句子朗读（MagicHub） | 没有 |
| [masc](data-versions.md#masc) | ar | 语音识别、热词增强语音识别 | 907.4 | 1,000 小时多方言阿拉伯语网络视频语音（MASC） | 没有 |
| [meeting_room_noise](data-versions.md#meeting_room_noise) | und | noise | 2.5 | 真实会议室底噪（AliMeeting、AISHELL-4） | `备份桶:audio-data-contract/datasets/meeting_room_noise/` |
| [mgb2](data-versions.md#mgb2) | ar | 语音识别、热词增强语音识别 | 1,215.5 | MGB-2 半岛电视台广播 dev/test | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/mgb2/` |
| [mit_ir_survey](data-versions.md#mit_ir_survey) | und | rir | 0.0 | MIT 日常环境实测冲激响应（270 条） | `备份桶:audio-data-contract/datasets/mit_ir_survey/` |
| [mls_de](data-versions.md#mls_de) | de | 语音识别 | 1,995.1 | 德语有声书朗读（MLS） | 快照 20260914、`备份桶:audio-data-contract/datasets/mls_de/` |
| [mls_es](data-versions.md#mls_es) | es | 语音识别、热词增强语音识别 | 937.7 | 西班牙语有声书朗读（MLS） | 快照 20260914、`备份桶:audio-data-contract/datasets/mls_es/` |
| [mls_fr](data-versions.md#mls_fr) | fr | 语音识别 | 1,096.7 | 法语有声书朗读（MLS） | 快照 20260914、`备份桶:audio-data-contract/datasets/mls_fr/` |
| [mls_pt](data-versions.md#mls_pt) | pt | 语音识别、热词增强语音识别 | 168.3 | MLS 葡语有声书朗读 | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/mls_pt/` |
| [musan](data-versions.md#musan) | und | noise | — | 噪声与音乐素材（MUSAN） | 快照 20260914、`备份桶:audio-data-contract/datasets/musan/` |
| [nurc_sp](data-versions.md#nurc_sp) | pt | 语音识别 | 13.0 | 圣保罗葡语访谈精选（NURC-SP 最小集） | `备份桶:audio-data-contract/datasets/nurc_sp_corpus_minimo/` |
| [open_large_bn](data-versions.md#open_large_bn) | bn | 语音识别 | 5,045.8 | 孟加拉语大规模语音识别数据 | 快照 20260914 |
| [quran_audio_ayah](data-versions.md#quran_audio_ayah) | ar | 语音识别 | 1,570.3 | 阿语逐节朗读，51 个朗读者标签，含两个文本字段 | 没有 |
| [quran_muaalem_duration](data-versions.md#quran_muaalem_duration) | ar | 语音识别 | 15.9 | 阿语朗读长音片段（仅 Madd 训练分片） | 没有 |
| [quranic_surah_exp](data-versions.md#quranic_surah_exp) | ar | 语音识别 | 3.6 | 阿拉伯语整章朗读样本 | 没有 |
| [real_rir_slr28](data-versions.md#real_rir_slr28) | und | 音频增强、rir | 0.1 | 真实房间冲激响应（OpenSLR 28） | 快照 20260914、`备份桶:audio-data-contract/datasets/real_rir_slr28/` |
| [rulibrispeech_ru](data-versions.md#rulibrispeech_ru) | ru | 语音识别 | 98.2 | 俄语有声书朗读（Russian LibriSpeech） | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/rulibrispeech_ru/` |
| [seoul_corpus](data-versions.md#seoul_corpus) | ko | 语音识别 | 42.8 | 首尔方言韩语自发口语访谈（Seoul Corpus） | 没有 |
| [sim_rir_slr26](data-versions.md#sim_rir_slr26) | und | rir | — | 模拟房间冲激响应（OpenSLR 26） | 快照 20260914、`备份桶:audio-data-contract/datasets/sim_rir_slr26/` |
| [sim_rir_slr28](data-versions.md#sim_rir_slr28) | und | rir | — | 模拟房间冲激响应（OpenSLR 28） | 快照 20260914、`备份桶:audio-data-contract/datasets/sim_rir_slr28/` |
| [slr37_bn](data-versions.md#slr37_bn) | bn | 语音识别 | 5.0 | 孟加拉语高质量 TTS 朗读（OpenSLR 37） | 快照 20260914、`备份桶:audio-data-contract/datasets/slr37_bn/` |
| [tadabur_ar](data-versions.md#tadabur_ar) | ar | 语音识别 | 1,445.9 | 阿拉伯语古兰经逐节朗读，含词级自动对齐和 671 个朗读者 | 没有 |
| [tarsila_asr](data-versions.md#tarsila_asr) | pt | 语音识别 | 72.5 | 巴西葡语 ASR 合并测试集（TARSILA） | `备份桶:audio-data-contract/datasets/tarsila_asr/` |
| [tedx_spanish](data-versions.md#tedx_spanish) | es | 语音识别 | 24.5 | TEDx 西语演讲（仅限非商用） | `备份桶:audio-data-contract/datasets/tedx_spanish/` |
| [tele_con_ciencia](data-versions.md#tele_con_ciencia) | es | 语音识别 | 28.3 | 墨西哥西语科普电视节目 | `备份桶:audio-data-contract/datasets/tele_con_ciencia/` |
| [thai_isan_dialect](data-versions.md#thai_isan_dialect) | th | 语音识别 | 29.1 | 泰国东北伊桑方言问答式自发语音 | 没有 |
| [treble10_rir](data-versions.md#treble10_rir) | und | rir | 1.5 | 10 个带家具房间的模拟房间冲激响应（Treble10） | 没有 |
| [voices_noise](data-versions.md#voices_noise) | und | noise | 128.3 | VOiCES 真实房间噪声与背景人声 | `备份桶:audio-data-contract/datasets/voices/` |
| [voxconverse](data-versions.md#voxconverse) | und | 说话人分段与归属 | 43.5 | YouTube 视频说话人日志评测（VoxConverse） | 没有 |
| [voxforge_spanish](data-versions.md#voxforge_spanish) | es | 语音识别 | 49.7 | VoxForge 西语朗读（多为西班牙） | `备份桶:audio-data-contract/datasets/voxforge_spanish/` |
| [voxpopuli_de](data-versions.md#voxpopuli_de) | de | 语音识别 | — | VoxPopuli 德语欧洲议会发言 | `备份桶:audio-data-contract/datasets/voxpopuli_de/` |
| [voxpopuli_fr](data-versions.md#voxpopuli_fr) | fr | 语音识别 | — | VoxPopuli 法语欧洲议会发言 | `备份桶:audio-data-contract/datasets/voxpopuli_fr/` |
| [warsh_recitations](data-versions.md#warsh_recitations) | ar | 语音识别 | 1,511.0 | 阿语 Warsh 读法朗读片段，59 位朗读者 | 没有 |
| [wham](data-versions.md#wham) | und | noise | — | WHAM! 噪声训练划分 | `备份桶:audio-data-contract/datasets/wham/` |
| [wham_noise](data-versions.md#wham_noise) | und | noise | 81.7 | 湾区餐厅、咖啡馆等真实环境噪声（WHAM!） | `备份桶:audio-data-contract/datasets/noise_open/` |
| [wikipedia_spanish](data-versions.md#wikipedia_spanish) | es | 语音识别 | 25.6 | 西语维基百科条目朗读 | `备份桶:audio-data-contract/datasets/wikipedia_spanish/` |
| [yodas_ar](data-versions.md#yodas_ar) | ar | 语音识别、热词增强语音识别 | 289.7 | YouTube 多语语音阿拉伯语部分（YODAS） | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/yodas_ar/` |
| [yodas_bn](data-versions.md#yodas_bn) | bn | 语音识别 | 27.1 | YouTube 多语语音孟加拉语部分（YODAS） | 快照 20260914、`备份桶:audio-data-contract/datasets/yodas_bn/` |
| [yodas_de](data-versions.md#yodas_de) | de | 语音识别 | 3,062.9 | YouTube 多语语音德语部分（YODAS） | 快照 20260914 |
| [yodas_es](data-versions.md#yodas_es) | es | 语音识别 | 3,737.8 | YouTube 多语语音西班牙语部分（YODAS） | 快照 20260914、`备份桶:audio-data-contract/datasets/yodas_es/` |
| [yodas_fr](data-versions.md#yodas_fr) | fr | 语音识别 | 2,423.7 | YouTube 多语语音法语部分（YODAS） | 快照 20260914 |
| [yodas_ja](data-versions.md#yodas_ja) | ja | 语音识别 | 1,094.2 | 日语普通识别训练 v1（清洗 + 热词） | 部分版本：快照 20260914、`备份桶:audio-data-contract/datasets/yodas_ja/` |
| [yodas_ko](data-versions.md#yodas_ko) | ko | 语音识别 | 2,774.3 | YouTube 多语语音韩语部分（YODAS） | 快照 20260914 |
| [yodas_ru](data-versions.md#yodas_ru) | ru | 语音识别 | 5,596.0 | YouTube 多语语音俄语部分（YODAS） | 快照 20260914 |
| [zeroth_korean](data-versions.md#zeroth_korean) | ko | 语音识别 | 52.9 | Zeroth-Korean 韩语朗读（评测留出） | 没有 |

## 下载来源声明

仅登记来源、版本和预期位置，不代表已下载或可训练。

| 数据集 | 版本 | 语言 | 支持任务 |
|---|---|---|---|
| [OpenSLR 159 AISHELL-5](../../catalog/download_queue.yaml#L1) | 1.0 | zh | 语音识别 |
| [ciempiess](../../catalog/ciempiess_original.yaml#L1) | official-2014 | es | 语音识别 |
| [common_voice_en](../../catalog/download_queue.yaml#L59) | 26.0 | en | 语音识别 |
| [common_voice_es](../../catalog/common_voice_es.yaml#L1) | 26.0 | es | 语音识别 |
| [common_voice_pt](../../catalog/common_voice_pt.yaml#L1) | 26.0 | pt | 语音识别 |
| [common_voice_yue](../../catalog/download_queue.yaml#L139) | 26.0 | yue | 语音识别 |
| [common_voice_zh](../../catalog/download_queue.yaml#L86) | 26.0 | zh | 语音识别 |
| [common_voice_zh_hk](../../catalog/download_queue.yaml#L113) | 26.0 | yue | 语音识别 |
| [crows_multilingual](../../catalog/crows_multilingual.yaml#L1) | hf-44e5d3e28604 | ar、de、en、es、fr、hi、id、ja、ko、mr、pt、ru、tr、ur、vi、zh | 语音识别 |
| [dataset_et_amharic](../../catalog/dataset_et_amharic.yaml#L1) | hf-4861d6445842 | am | 语音识别 |
| [dialogs_ru](../../catalog/dialogs_ru.yaml#L1) | hf-a74ff44d8d27 | ru | 语音合成 |
| [gigaspeech2](../../catalog/download_queue.yaml#L165) | hf-8dc0d0e502b7 | id、th、vi | 语音识别 |
| [gigaspeech3](../../catalog/gigaspeech3.yaml#L1) | hf-4e7b87a9df60 | ar | 语音识别 |
| [granary](../../catalog/download_queue.yaml#L200) | hf-0fe23a860e35 | multi | 语音识别、语音翻译 |
| [granary](../../catalog/granary_v2.yaml#L1) | v2-hf-f835695fb5cc | multi | 语音识别、语音翻译 |
| [indic_diarbench](../../catalog/indic_diarbench.yaml#L1) | hf-92877bad8aab | as、bn、brx、doi、gu、hi、kn、kok、ks、mai、ml、mni、mr、ne、or、pa、sa、sat、sd、ta、te、ur | 语音识别、说话人分段与归属、带说话人标注的语音识别 |
| [iscslp2026_cot_tts](../../catalog/iscslp2026_cot_tts.yaml#L1) | hf-968bbb0e6244 | en、zh | 语音合成 |
| [kasaspeech](../../catalog/kasaspeech.yaml#L1) | hf-4bbaf47a5a46 | en、tw | 语音识别、语码转换语音识别 |
| [lemas](../../catalog/download_queue.yaml#L250) | hf-91f0c1b9a29f | multi | 语音识别 |
| [loquacious_set](../../catalog/loquacious_set.yaml#L1) | hf-0e84cdb9e4b8 | en | 语音识别 |
| [multitalk_ft](../../catalog/multitalk.yaml#L38) | hf-18038b5d4cdd | zh、en | 带说话人标注的语音识别 |
| [multitalk_pt](../../catalog/multitalk.yaml#L1) | hf-8196ea3cadda | zh、en | 带说话人标注的语音识别 |
| [omnilingual-asr-corpus](../../catalog/download_queue.yaml#L225) | hf-8648ba894637 | multi | 语音识别 |
| [peoples_speech](../../catalog/peoples_speech.yaml#L1) | hf-f10597c5d3d3 | en | 语音识别 |
| [reazonspeech](../../catalog/download_queue.yaml#L274) | hf-0df78f991f6a | ja | 语音识别 |
| [sada](../../catalog/sada.yaml#L1) | hf-094fe2c0fe4b | ar | 语音识别 |
| [smiip_tv](../../catalog/smiip_tv.yaml#L1) | openslr-156 | zh | 声纹验证 |
| [svq](../../catalog/svq.yaml#L1) | hf-74f17ec92f06 | ar、bn、en、fi、gu、hi、id、ja、kn、ko、ml、mr、ru、sw、ta、te、ur | 语音识别 |
| [tagarela](../../catalog/tagarela.yaml#L1) | hf-a66648fc4938 | pt | 语音识别、语音合成 |
| [waxal_tts](../../catalog/waxal_tts.yaml#L1) | hf-5f4d8ca24f2b | ach、bau、ewe、fat、ful、hau、ibo、kik、lug、luo、nyn、pcm、swa、twi、yor | 语音合成 |
| [yo_cpt_kk](../../catalog/yo_cpt.yaml#L41) | hf-a8c2d1a23de4 | kk | 语音合成、语音识别 |
| [yo_cpt_ru](../../catalog/yo_cpt.yaml#L1) | hf-f2f92c5ecf6b | ru | 语音合成、语音识别 |
| [yodas3](../../catalog/yodas3.yaml#L1) | hf-81d802f45a1c | multi | 语音识别 |

## 训练混合配方

这些配方复用上面的数据，不增加源数据集数量或时长。

- [icefall_v10_farfield_replay@prepared-20260908](../../catalog/icefall_v10_replay.yaml#L1)

## 数据声明与维护

- [目录说明](../../catalog/README.md)：声明写法、评测留出、同句检查和构造记录。
- [组织规范](../reference/data-organization.md)：数据身份、版本、处理层与视图。
- 新增数据时登记任务、语言、`provenance.summary`（一句话简介）和顶层 split 的 `statistics.duration_hours`；未知时长留空，不填 0。
- 更新 catalog（含 `catalog/backups/`）或 views 后运行 `audio-data-contract generate-overview`；CI 用 `--check` 检查本页、版本明细和图表同步。
