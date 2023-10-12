const { Client, Environment, ApiError } = require("square");

const client = new Client({
    accessToken: 'EAAAEJGftLrMjJpHObZnrwTpl-1ng5X-83a706OcepyWz1qOUh9-hxZQ4SX073Cg',
    environment: 'sandbox',
  });
  
async function getShifts() {
    try {
        const response = await client.laborApi.searchShifts({});
        console.log(response.result);
      } catch(error) {
        console.log(error);
    }   
}