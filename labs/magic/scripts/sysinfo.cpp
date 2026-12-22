#include <unistd.h>
#include <iostream>
#include <cstdio>
#include <memory>
#include <stdexcept>
#include <string>
#include <array>
std::string exec(const char* cmd) {
 std::array<char,128> buffer; std::string result;
 std::unique_ptr<FILE,decltype(&pclose)> pipe(popen(cmd,"r"),pclose);
 if(!pipe) throw std::runtime_error("popen failed");
 while(fgets(buffer.data(),buffer.size(),pipe.get())) result+=buffer.data();
 return result;
}
int main() {
 setuid(0); setgid(0);
 std::cout<<"====================Hardware Info===================="<<std::endl<<exec("lshw -short")<<std::endl;
 std::cout<<"====================Disk Info===================="<<std::endl<<exec("fdisk -l")<<std::endl;
 std::cout<<"====================CPU Info===================="<<std::endl<<exec("cat /proc/cpuinfo")<<std::endl;
 std::cout<<"====================MEM Usage===================="<<std::endl<<exec("free -h");
}