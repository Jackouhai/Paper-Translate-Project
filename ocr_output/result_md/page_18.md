![Image 0_0](images/page_18_img_0_0.jpg)
<|ref|>image_caption<|/ref|><|det|>[[115, 660, 883, 743]]<|/det|>
<center>Figure 12 | We retain DeepSeek-OCR's capabilities in general visual understanding, mainly including image description, object detection, grounding, etc. Meanwhile, due to the inclusion of text-only data, DeepSeek-OCR's language capabilities are also retained. Note that since we do not include SFT (Supervised Fine-Tuning) stage, the model is not a chatbot, and some capabilities need completion prompts to be activated. </center>  

<|ref|>sub_title<|/ref|><|det|>[[117, 766, 255, 784]]<|/det|>
## 5. Discussion  

<|ref|>text<|/ref|><|det|>[[115, 797, 883, 895]]<|/det|>
Our work represents an initial exploration into the boundaries of vision-text compression, investigating how many vision tokens are required to decode \(N\) text tokens. The preliminary results are encouraging: DeepSeek- OCR achieves near- lossless OCR compression at approximately \(10 \times\) ratios, while \(20 \times\) compression still retains \(60\%\) accuracy. These findings suggest promising directions for future applications, such as implementing optical processing for dialogue histories beyond \(k\) rounds in multi- turn conversations to achieve \(10 \times\) compression efficiency.