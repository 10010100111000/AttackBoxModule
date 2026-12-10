module.exports = function (robot) {
  robot.respond(/help$/i, function (response) {
    response.send(
      'Available commands:\n' +
      'list [directory] - list a directory in the sales archive\n' +
      'file <path> - read a file from the sales archive'
    );
  });
};
