ObjC.import('PDFKit'); ObjC.import('AppKit');
function run(argv){
  var doc=$.PDFDocument.alloc.initWithURL($.NSURL.fileURLWithPath(argv[0]));
  var pages=argv[2].split(',');var w=parseInt(argv[3]||'900');
  for(var j=0;j<pages.length;j++){var i=parseInt(pages[j])-1;var pg=doc.pageAtIndex(i);
    var img=pg.thumbnailOfSizeForBox($.NSMakeSize(w,w*1.414),$.kPDFDisplayBoxMediaBox);
    var rep=$.NSBitmapImageRep.imageRepWithData(img.TIFFRepresentation);
    var png=rep.representationUsingTypeProperties($.NSBitmapImageFileTypePNG,$());
    png.writeToFileAtomically(argv[1]+'/pg'+(i+1)+'.png',true);}
  return 'ok';
}
