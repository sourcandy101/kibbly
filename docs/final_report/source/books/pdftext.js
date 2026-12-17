ObjC.import('PDFKit');
function run(argv){
  var doc=$.PDFDocument.alloc.initWithURL($.NSURL.fileURLWithPath(argv[0]));
  var a=parseInt(argv[1]),b=parseInt(argv[2]);var out=[];
  out.push('PAGES '+doc.pageCount);
  for(var i=a;i<=Math.min(b,doc.pageCount-1);i++){var s=doc.pageAtIndex(i).string;out.push('=== page '+(i+1)+'\n'+(s?s.js:''));}
  return out.join('\n');
}
