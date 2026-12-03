using System.Threading.RateLimiting;
using Microsoft.EntityFrameworkCore;
using TodoApi.Models;

var builder = WebApplication.CreateBuilder(args);

// Rate limiting (Day 4, D4.6): fixed window, 10 requests per 10 seconds, answered with 429.
// It is switched off unless RateLimit__Enabled=true is set, so the earlier labs keep working.
var rateLimitEnabled = builder.Configuration.GetValue<bool>("RateLimit:Enabled");
if (rateLimitEnabled)
{
    builder.Services.AddRateLimiter(options =>
    {
        options.RejectionStatusCode = StatusCodes.Status429TooManyRequests;
        options.OnRejected = (context, _) =>
        {
            context.HttpContext.Response.Headers.RetryAfter = "10";
            return ValueTask.CompletedTask;
        };
        options.GlobalLimiter = PartitionedRateLimiter.Create<HttpContext, string>(_ =>
            RateLimitPartition.GetFixedWindowLimiter("all-requests", _ => new FixedWindowRateLimiterOptions
            {
                PermitLimit = 10,
                Window = TimeSpan.FromSeconds(10),
                QueueLimit = 0,
                AutoReplenishment = true,
            }));
    });
}

// Add services to the container.

builder.Services.AddControllers();
builder.Services.AddDbContext<TodoContext>(opt =>
    opt.UseInMemoryDatabase("TodoList"));
// Learn more about configuring Swagger/OpenAPI at https://aka.ms/aspnetcore/swashbuckle
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();

var app = builder.Build();

// Configure the HTTP request pipeline.
if (app.Environment.IsDevelopment())
{
    app.UseSwagger();
    app.UseSwaggerUI();
}

app.UseHttpsRedirection();

if (rateLimitEnabled)
{
    app.UseRateLimiter();
}

app.UseAuthorization();

app.MapControllers();

// ---------------------------------------------------------------------------
// Lab endpoints (Course Task 1.6) - controllable behaviour for load-test practice
// ---------------------------------------------------------------------------

// Waits {ms} milliseconds before answering: simulates a slow dependency.
app.MapGet("/lab/delay/{ms:int}", async (int ms) =>
{
    ms = Math.Clamp(ms, 0, 60_000);
    await Task.Delay(ms);
    return Results.Ok(new { delayedMs = ms });
});

// Returns the HTTP status code you ask for: simulates errors (500, 503, 429, ...).
app.MapGet("/lab/status/{code:int}", (int code) =>
    code is >= 100 and <= 599
        ? Results.StatusCode(code)
        : Results.BadRequest(new { error = "code must be between 100 and 599" }));

// Returns a body of {kb} kilobytes: simulates large responses / network cost.
app.MapGet("/lab/payload/{kb:int}", (int kb) =>
{
    kb = Math.Clamp(kb, 0, 10_240);
    return Results.Text(new string('x', kb * 1024), "text/plain");
});

// Sends the request body straight back: checks that what the script sends arrives intact.
app.MapPost("/lab/echo", async (HttpRequest request) =>
{
    using var reader = new StreamReader(request.Body);
    var body = await reader.ReadToEndAsync();
    return Results.Text(body, request.ContentType ?? "text/plain");
});

app.Run();
