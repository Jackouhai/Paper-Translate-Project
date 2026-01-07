![Image 0_0](images/page_5_img_0_0.jpg)
<|ref|>image_caption<|/ref|><|det|>[[115, 260, 881, 327]]<|/det|>
<center>Figure 3 | The architecture of DeepSeek-OCR. DeepSeek-OCR consists of a DeepEncoder and a DeepSeek-3B-MoE decoder. DeepEncoder is the core of DeepSeek-OCR, comprising three components: a SAM [17] for perception dominated by window attention, a CLIP [29] for knowledge with dense global attention, and a \(16\times\) token compressor that bridges between them. </center>  

<|ref|>sub_title<|/ref|><|det|>[[116, 350, 279, 368]]<|/det|>
## 3. Methodology  

<|ref|>sub_title<|/ref|><|det|>[[116, 382, 259, 398]]<|/det|>
### 3.1. Architecture  

<|ref|>text<|/ref|><|det|>[[115, 408, 882, 540]]<|/det|>
As shown in Figure 3, DeepSeek- OCR enjoys a unified end- to- end VLM architecture consisting of an encoder and a decoder. The encoder (namely DeepEncoder) is responsible for extracting image features and tokenizing as well as compressing visual representations. The decoder is used for generating the required result based on image tokens and prompts. DeepEncoder is approximately 380M in parameters, mainly composed of an 80M SAM- base [17] and a 300M CLIP- large [29] connected in series. The decoder adopts a 3B MoE [19, 20] architecture with 570M activated parameters. In the following paragraphs, we will delve into the model components, data engineering, and training skills.  

<|ref|>sub_title<|/ref|><|det|>[[116, 562, 267, 578]]<|/det|>
### 3.2. DeepEncoder  

<|ref|>text<|/ref|><|det|>[[116, 588, 882, 668]]<|/det|>
To explore the feasibility of contexts optical compression, we need a vision encoder with the following features: 1. Capable of processing high resolutions; 2. Low activation at high resolutions; 3. Few vision tokens; 4. Support for multiple resolution inputs; 5. Moderate parameter count. However, as described in the Section 2.1, current open- source encoders cannot fully satisfy all these conditions. Therefore, we design a novel vision encoder ourselves, named DeepEncoder.  

<|ref|>title<|/ref|><|det|>[[117, 688, 400, 704]]<|/det|>
#### 3.2.1. Architecture of DeepEncoder  

<|ref|>text<|/ref|><|det|>[[115, 714, 882, 891]]<|/det|>
DeepEncoder mainly consists of two components: a visual perception feature extraction component dominated by window attention, and a visual knowledge feature extraction component with dense global attention. To benefit from the pretraining gains of previous works, we use SAM- base (patch- size 16) and CLIP- large as the main architectures for the two components respectively. For CLIP, we remove the first patch embedding layer since its input is no longer images but output tokens from the previous pipeline. Between the two components, we borrow from Vary [36] and use a 2- layer convolutional module to perform \(16\times\) downsampling of vision tokens. Each convolutional layer has a kernel size of 3, stride of 2, padding of 1, and channels increase from 256 to 1024. Assuming we input a \(1024\times 1024\) image, the DeepEncoder will segment it into \(1024 / 16\times 1024 / 16 = 4096\) patch tokens. Since the first half of encoder is dominated by window attention and only 80M, the activation is acceptable. Before entering global attention,