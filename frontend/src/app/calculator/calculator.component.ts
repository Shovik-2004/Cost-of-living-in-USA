import { Component } from '@angular/core';
import { HttpClient } from '@angular/common/http';

@Component({
  selector: 'app-calculator',
  templateUrl: './calculator.component.html',
  standalone: false,
  styleUrls: ['./calculator.component.scss']
})
export class CalculatorComponent {
  result: any;

  form = {
    city: '',
    accommodation_type: 'Own apartment',
    location: 'City Center',
    meals_out: { breakfast: 0, lunch: 0, dinner: 0 },
    food_budget: '$$',
    transport_frequency: 'Sometimes',
    social_frequency: 'Occasionally',
    phone_plan_budget: '$$',
    exercise_type: 'Gym',
    clothing_items: 2,
    clothing_budget: '$$'
  };

  cities: string[] = [];
  objectKeys = Object.keys;

  constructor(private http: HttpClient) {
  this.http.get<any>('http://127.0.0.1:8000/api/cities/').subscribe(res => {
    this.cities = res.cities;
    if (this.cities.length > 0) this.form.city = this.cities[0];
  });
}

  submit() {
    this.http.post('http://127.0.0.1:8000/api/calculate/', this.form).subscribe(res => {
      this.result = res;
    });
  }
}
