import { ComponentFixture, TestBed } from '@angular/core/testing';

import { NextMeeting } from './next-meeting';

describe('NextMeeting', () => {
  let component: NextMeeting;
  let fixture: ComponentFixture<NextMeeting>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [NextMeeting]
    })
    .compileComponents();

    fixture = TestBed.createComponent(NextMeeting);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
