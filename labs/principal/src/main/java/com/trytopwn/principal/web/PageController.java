package com.trytopwn.principal.web;

import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;

@Controller
public class PageController {
    @GetMapping("/login")
    public String login() { return "forward:/login.html"; }

    @GetMapping("/dashboard")
    public String dashboard() { return "forward:/dashboard.html"; }

    @GetMapping("/users")
    public String users() { return "forward:/users.html"; }

    @GetMapping("/profile")
    public String profile() { return "forward:/profile.html"; }

    @GetMapping("/settings")
    public String settings() { return "forward:/settings.html"; }

    @GetMapping("/about")
    public String about() { return "forward:/about.html"; }

    @GetMapping("/help")
    public String help() { return "forward:/help.html"; }
}
