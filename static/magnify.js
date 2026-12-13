function magnify(imgID, zoom) {
    var img, glass, w, h, bw;
    img = document.getElementById(imgID);
    console.log(img)
    /*create magnifier glass:*/
    glass = document.createElement("DIV");
    glass.setAttribute("class", "img-magnifier-glass");
    /*insert magnifier glass:*/
    img.parentElement.insertBefore(glass, img);
    /*set background properties for the magnifier glass:*/
    glass.style.backgroundImage = "url('" + img.src + "')";
    glass.style.backgroundRepeat = "no-repeat";
    bw = 3;
    w = glass.offsetWidth / 2;
    h = glass.offsetHeight / 2;
    /*execute a function when someone moves the magnifier glass over the image:*/
    img.addEventListener("mouseenter", () => {
      /* Measure now, not at page load: images further down may not have loaded yet, so their width and height were still 0 then */
      glass.style.backgroundSize = (img.width * zoom) + "px " + (img.height * zoom) + "px";
      glass.style.visibility = "visible";
    });
    img.addEventListener("mouseleave", () => { glass.style.visibility = "hidden"; });
    img.addEventListener("mousemove", moveMagnifier);
    /*and also for touch screens:*/
    img.addEventListener("touchmove", moveMagnifier);
    function moveMagnifier(e) {
      var pos, x, y;
      /*prevent any other actions that may occur when moving over the image*/
      e.preventDefault();
      /*get the cursor's x and y positions:*/
      pos = getCursorPos(e);
      x = pos.x;
      y = pos.y;
      /*prevent the magnifier glass from being positioned outside the image:*/
      if (x > img.width - (w / zoom)) {x = img.width - (w / zoom);}
      if (x < w / zoom) {x = w / zoom;}
      if (y > img.height - (h / zoom)) {y = img.height - (h / zoom);}
      if (y < h / zoom) {y = h / zoom;}
      /*set the position of the magnifier glass:*/
      glass.style.left = (x - w) + "px";
      glass.style.top = (y - h) + "px";
      /*display what the magnifier glass "sees":*/
      glass.style.backgroundPosition = "-" + ((x * zoom) - w + bw) + "px -" + ((y * zoom) - h + bw) + "px";
    }
    function getCursorPos(e) {
      var a, x = 0, y = 0;
      e = e || window.event;
      /*get the x and y positions of the image:*/
      a = img.getBoundingClientRect();
      /*calculate the cursor's x and y coordinates, relative to the image:*/
      x = e.pageX - a.left;
      y = e.pageY - a.top;
      /*consider any page scrolling:*/
      x = x - window.pageXOffset;
      y = y - window.pageYOffset;
      return {x : x, y : y};
    }
  }

document.addEventListener("DOMContentLoaded", function(){
    //get image
    //add event listener
    //call magnify on the image 
    // Only on a wide screen with a mouse. On a phone a touch drag would be swallowed by the glass,
    // and tapping the image opens it full size instead.
    if (!window.matchMedia("(min-width: 48rem) and (hover: hover)").matches) return
    const images = document.querySelectorAll("img.page__image")
    images.forEach((image) => magnify(image.id, 3))
    
})