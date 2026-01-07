![Image 0_0](images/page_6_img_0_0.jpg)
<|ref|>image_caption<|/ref|><|det|>[[115, 269, 881, 318]]<|/det|>
<center>Figure 4 | To test model performance under different compression ratios (requiring different numbers of vision tokens) and enhance the practicality of DeepSeek-OCR, we configure it with multiple resolution modes. </center>  

<|ref|>text<|/ref|><|det|>[[115, 342, 881, 376]]<|/det|>
the 4096 tokens go through the compression module and the token count becomes \(4096 / 16 = 256\) , thus making the overall activation memory controllable.  

<|ref|>table<|/ref|><|det|>[[166, 431, 829, 535]]<|/det|>
<|ref|>table_caption<|/ref|><|det|>[[115, 386, 881, 420]]<|/det|>
Table 1 | Multi resolution support of DeepEncoder. For both research and application purposes, we design DeepEncoder with diverse native resolution and dynamic resolution modes.   

<table><tr><td rowspan="2">Mode</td><td colspan="4">Native Resolution</td><td colspan="2">Dynamic Resolution</td></tr><tr><td>Tiny</td><td>Small</td><td>Base</td><td>Large</td><td>Gundam</td><td>Gundam-M</td></tr><tr><td>Resolution</td><td>512</td><td>640</td><td>1024</td><td>1280</td><td>640+1024</td><td>1024+1280</td></tr><tr><td>Tokens</td><td>64</td><td>100</td><td>256</td><td>400</td><td>n×100+256</td><td>n×256+400</td></tr><tr><td>Process</td><td colspan="3">resize resize padding padding</td><td colspan="3">resize + padding resize + padding</td></tr></table>  

<|ref|>title<|/ref|><|det|>[[117, 560, 396, 576]]<|/det|>
#### 3.2.2. Multiple resolution support  

<|ref|>text<|/ref|><|det|>[[115, 586, 881, 636]]<|/det|>
Suppose we have an image with 1000 optical characters and we want to test how many vision tokens are needed for decoding. This requires the model to support a variable number of vision tokens. That is to say the DeepEncoder needs to support multiple resolutions.  

<|ref|>text<|/ref|><|det|>[[115, 642, 881, 725]]<|/det|>
We meet the requirement aforementioned through dynamic interpolation of positional encodings, and design several resolution modes for simultaneous model training to achieve the capability of a single DeepSeek- OCR model supporting multiple resolutions. As shown in Figure 4, DeepEncoder mainly supports two major input modes: native resolution and dynamic resolution. Each of them contains multiple sub- modes.  

<|ref|>text<|/ref|><|det|>[[115, 731, 881, 844]]<|/det|>
Native resolution supports four sub- modes: Tiny, Small, Base, and Large, with corresponding resolutions and token counts of \(512 \times 512\) (64), \(640 \times 640\) (100), \(1024 \times 1024\) (256), and \(1280 \times 1280\) (400) respectively. Since Tiny and Small models have relatively small resolutions, to avoid wasting vision tokens, images are processed by directly resizing the original shape. For Base and Large modes, in order to preserve the original image aspect ratio, images are padded to the corresponding size. After padding, the number of valid vision tokens is less than the actual number of vision tokens, with the calculation formula being:  

<|ref|>equation<|/ref|><|det|>[[250, 855, 880, 874]]<|/det|>
\[N_{valid} = \lceil N_{actual}\times [1 - ((max(w,h) - min(w,h)) / (max(w,h)))]\rceil \quad (1)\]  

<|ref|>text<|/ref|><|det|>[[115, 885, 716, 902]]<|/det|>
where \(w\) and \(h\) represent the width and height of the original input image.