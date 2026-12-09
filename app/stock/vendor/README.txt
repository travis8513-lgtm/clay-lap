These are third-party libraries used by the Parts Stock page (app/stock/index.html).
They are saved with the page so scanning, labels and reading part numbers from a photo work with no signal, and so nothing is fetched from other websites.
Do not edit these files.

zxing-browser.min.js
  @zxing/browser 0.2.1 (MIT license). Includes the ZXing barcode reader (Apache-2.0 license).
  Reads barcodes from the camera or from a photo.
  Source: https://registry.npmjs.org/@zxing/browser/-/browser-0.2.1.tgz (file umd/zxing-browser.min.js)

JsBarcode.all.min.js
  JsBarcode 3.12.3 (MIT license). Draws the Code 128 barcodes on printed labels.
  Source: https://registry.npmjs.org/jsbarcode/-/jsbarcode-3.12.3.tgz (file dist/JsBarcode.all.min.js)

LICENSE-zxing-browser.txt, LICENSE-zxing.txt, LICENSE-jsbarcode.txt
  The license texts. LICENSE-zxing.txt is from @zxing/library 0.23.0 (Apache-2.0).

ocr/  (reads part numbers from a photo, on this phone; used by "Add from a photo" and "Read the part number")
  Tesseract.js 7.0.0 (Apache-2.0), its OCR engine tesseract.js-core 7.0.0 (Apache-2.0), and the English
  language data @tesseract.js-data/eng 1.0.0 (MIT), model 4.0.0_best_int. The reader loads only when a photo is read.
  Sources: https://registry.npmjs.org/tesseract.js/-/tesseract.js-7.0.0.tgz
           https://registry.npmjs.org/tesseract.js-core/-/tesseract.js-core-7.0.0.tgz
           https://registry.npmjs.org/@tesseract.js-data/eng/-/eng-1.0.0.tgz
  Each file below is copied unchanged from the package named, except LICENSE-tesseract-bundled.txt, which joins
  two notice files from tesseract.js 7.0.0 (dist/tesseract.min.js.LICENSE.txt, then dist/worker.min.js.LICENSE.txt, one line break between).
  Files, with SHA-256 checksums:
    tesseract.min.js                        (tesseract.js dist/tesseract.min.js)
      000c27d9cd0def655f77b36c72a389c0ab13793aa31cb4d7aab56d09c0afbc7e
    worker.min.js                           (tesseract.js dist/worker.min.js)
      576b7df7e3393e137e51849357c9adb53fe7ac1bb69bfa06cf3d61520f182c6d
    tesseract-core-simd-lstm.wasm.js        (tesseract.js-core, used on phones that run WebAssembly SIMD)
      c58b46a4c796c0b8afccf77591d5b875b6896b45d402bbce8caa6f5362447b38
    tesseract-core-lstm.wasm.js             (tesseract.js-core, used on older phones)
      eef5f8b2f8e20e150680b20adaec4a60babafee3adbe8a94583c81fee46e8680
    eng.traineddata.gz                      (@tesseract.js-data/eng, model 4.0.0_best_int)
      45b4cb346724ac1774f1c36f42f182b887bcdb28ebe63e6fff90ac41f3fcff91
  Licence texts: LICENSE-tesseract.js.txt (tesseract.js), LICENSE-tesseract-core.txt (tesseract.js-core),
  LICENSE-tesseract-bundled.txt (notices for code bundled inside tesseract.min.js and worker.min.js).
