(function () {
  "use strict";

  // The API hostname is intentionally discoverable in this public bundle.
  var reviewsEndpoint = "http://api-prod.horizontall.test/reviews";

  new Vue({
    el: "#app",
    data: {
      reviews: [],
      reviewsLoading: true,
      reviewsError: false
    },
    mounted: function () {
      var vm = this;

      fetch(reviewsEndpoint, {
        method: "GET",
        headers: {
          Accept: "application/json"
        }
      })
        .then(function (response) {
          if (!response.ok) {
            throw new Error("Review request failed");
          }
          return response.json();
        })
        .then(function (records) {
          if (!Array.isArray(records)) {
            throw new Error("Unexpected review response");
          }

          vm.reviews = records.filter(function (record) {
            return record
              && Number.isInteger(Number(record.id))
              && typeof record.name === "string"
              && typeof record.description === "string"
              && Number(record.stars) >= 1
              && Number(record.stars) <= 5;
          });
          vm.reviewsLoading = false;
        })
        .catch(function () {
          vm.reviewsError = true;
          vm.reviewsLoading = false;
        });
    }
  });
})();
