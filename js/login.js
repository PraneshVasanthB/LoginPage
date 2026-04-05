$('#loginBtn').click(function() {
    const loginData = {
        username: $('#loginUser').val(),
        password: $('#loginPass').val()
    };
    $.ajax({
        url: 'http://localhost:5000/login',
        type: 'POST',
        contentType: 'application/json',
        data: JSON.stringify(loginData),
        success: function(res) {
            // STRICT REQUIREMENT: Maintain session via LocalStorage
            localStorage.setItem('sessionToken', res.token);
            window.location.href = "profile.html";
        },
        error: function() { alert("Invalid login"); }
    });
});