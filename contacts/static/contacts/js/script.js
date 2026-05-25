function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== "") {
    const cookies = document.cookie.split(";");
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      // Does this cookie string begin with the name we want?
      if (cookie.substring(0, name.length + 1) === (name + "=")) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}



function displayFileName(input) {
  const fileName = input.files[0] ? input.files[0].name : "No file..."; 
  document.getElementById('file-chosen').textContent = fileName;
  // Optional: Add a green glow when a file is ready
  document.getElementById('file-chosen').classList.add('text-green-600', 'not-italic', 'font-medium');
}


$('#contacts').on('click', '.delete-link', function(e) {
  e.preventDefault();

  const $link = $(this);

  $.ajax({
    url: $link.attr('href'),
    type: "POST",
    dataType: "json",
    headers: {
      "X-Requested-With": "XMLHttpRequest",
      "X-CSRFToken": getCookie("csrftoken"), // function to get coookie by name 
    },
    success: function (data) {
      if (data.success) {
        const $item = $link.closest('.contact-item');
        
        $item.addClass('fade-out');
        
        $item.one('transitionend', function () {
          $item.remove();
        });
      };
    },
    error: (error) => {
      console.log(error);
    }
  })
})
