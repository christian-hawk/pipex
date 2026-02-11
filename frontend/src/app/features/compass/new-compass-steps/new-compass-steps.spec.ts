import { ComponentFixture, TestBed } from '@angular/core/testing';

import { NewCompassSteps } from './new-compass-steps';

describe('NewCompassSteps', () => {
  let component: NewCompassSteps;
  let fixture: ComponentFixture<NewCompassSteps>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [NewCompassSteps]
    })
    .compileComponents();

    fixture = TestBed.createComponent(NewCompassSteps);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
