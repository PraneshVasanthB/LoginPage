$('#regBtn').click(function() {
    const password = $('#regPass').val();
    const confirmPassword = $('#confirmPass').val();
    const username = $('#regUser').val();

    // Client-side validation
    if (password !== confirmPassword) {
        $('#regError').text("Passwords do not match!");
        return;
    }

    if (!username || !password) {
        $('#regError').text("Please fill in all fields.");
        return;
    }

    const userData = {
        username: username,
        password: password
    };

    $.ajax({
        url: 'http://localhost:5000/register',
        type: 'POST',
        contentType: 'application/json',
        data: JSON.stringify(userData),
        success: function() { 
            alert("Registration successful!"); 
            window.location.href = "login.html";
        },
        error: function(xhr) {
            $('#regError').text("Registration failed. Username might be taken.");
        }
    });
});