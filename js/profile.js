$(document).ready(function() {
    const token = localStorage.getItem('sessionToken');
    if (!token) window.location.href = "login.html";

    // Load Profile from MongoDB
    $.ajax({
        url: 'http://localhost:5000/profile',
        type: 'POST',
        contentType: 'application/json',
        data: JSON.stringify({ token: token, action: 'get' }),
        success: function(data) {
            $('#age').val(data.age);
            $('#dob').val(data.dob);
            $('#contact').val(data.contact);
        }
    });

    // Update Profile
    $('#updateBtn').click(function() {
        const updateData = {
            token: token,
            action: 'update',
            age: $('#age').val(),
            dob: $('#dob').val(),
            contact: $('#contact').val()
        };
        $.ajax({
            url: 'http://localhost:5000/profile',
            type: 'POST',
            contentType: 'application/json',
            data: JSON.stringify(updateData),
            success: function() { alert("Profile saved to MongoDB!"); }
        });
    });
});